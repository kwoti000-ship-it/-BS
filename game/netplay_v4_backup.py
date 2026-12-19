# -*- coding: utf-8 -*-
"""
유준스타즈 온라인 1:1 (방코드) — 서버 없이 공개 MQTT 릴레이만 사용하는 락스텝 넷코드.

원리
- 두 기기가 같은 시드로 같은 시뮬레이션을 60Hz 고정 틱으로 돌린다.
- 매 틱마다 서로의 '입력(7비트)'만 주고받는다. (캐릭터 위치 같은 상태는 안 보냄)
- 상대 입력이 도착해야 다음 틱으로 넘어간다 (락스텝).
- 방코드 6자리 = 공개 브로커의 토픽 이름. 내 서버는 없다.
"""
import os
import time
import random
import struct
import threading
import queue
import zlib

import pygame

# 공개 무료 MQTT 브로커 (방코드 첫 자리로 어느 브로커인지 정해짐: 0-3, 4-6, 7-9)
BROKERS = [
    ("broker.emqx.io", 1883),
    ("broker.hivemq.com", 1883),
    ("test.mosquitto.org", 1883),
]
TOPIC_ROOT = "yjbs1"
HOST_ID = "h00000000"       # 모든 id 는 9글자 고정 (UDP 패킷 헤더/ S 메시지 목록에서 사용)
TICK_HZ = 60
DT = 1.0 / TICK_HZ

# 입력 비트
B_UP, B_DOWN, B_LEFT, B_RIGHT, B_BLINK, B_Q, B_E = 1, 2, 4, 8, 16, 32, 64


def broker_index_for_code(code):
    d = int(code[0])
    return 0 if d <= 3 else (1 if d <= 6 else 2)


# ----------------------------------------------------------------------------
# 전송 계층: 모든 참가자가 자기 토픽(root/code/<id>)에 발행, root/code/+ 를 구독 (풀메시)
# ----------------------------------------------------------------------------
def probe_brokers(timeout=1.6):
    """각 공개 브로커까지 TCP 접속 시간을 동시에 재서 빠른 순서의 인덱스 목록을 돌려준다."""
    import socket
    res = {}

    def work(i):
        host, port = BROKERS[i]
        t0 = time.time()
        try:
            s = socket.create_connection((host, port), timeout=timeout)
            s.close()
            res[i] = time.time() - t0
        except Exception:
            res[i] = 99.0
    th = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(len(BROKERS))]
    for t in th:
        t.start()
    for t in th:
        t.join(timeout + 0.3)
    return sorted(range(len(BROKERS)), key=lambda i: res.get(i, 99.0)), res


STUN_SERVERS = [("stun.l.google.com", 19302), ("stun.cloudflare.com", 3478), ("stun1.l.google.com", 19302)]


def _stun_query(sock, server, timeout=1.0):
    """STUN Binding 요청으로 이 UDP 소켓의 공인 (ip, port) 를 알아낸다. 실패 시 None."""
    import socket
    tid = os.urandom(12)
    req = struct.pack(">HHI", 0x0001, 0, 0x2112A442) + tid
    try:
        addr = socket.gethostbyname(server[0])
        sock.sendto(req, (addr, server[1]))
        sock.settimeout(timeout)
        while True:
            data, _a = sock.recvfrom(2048)
            if len(data) >= 20 and data[8:20] == tid and data[0:2] == b"\x01\x01":
                i = 20
                while i + 4 <= len(data):
                    t, l = struct.unpack(">HH", data[i:i + 4])
                    v = data[i + 4:i + 4 + l]
                    if t == 0x0020 and l >= 8 and v[1] == 1:      # XOR-MAPPED-ADDRESS (IPv4)
                        port = struct.unpack(">H", v[2:4])[0] ^ 0x2112
                        ip = bytes(b ^ m for b, m in zip(v[4:8], b"\x21\x12\xa4\x42"))
                        return ".".join(str(x) for x in ip), port
                    if t == 0x0001 and l >= 8 and v[1] == 1:      # MAPPED-ADDRESS
                        return ".".join(str(x) for x in v[4:8]), struct.unpack(">H", v[2:4])[0]
                    i += 4 + ((l + 3) & ~3)
                return None
    except Exception:
        return None
    finally:
        try:
            sock.settimeout(None)
        except Exception:
            pass


class MqttTransport:
    echoes = True      # 핑(P)은 네트워크 스레드에서 즉시 되돌려줌 -> 프레임이 느려도 핑이 안 부풀음

    def __init__(self, host, port, code, my_id):
        self.host, self.port, self.code, self.my_id = host, port, code, my_id
        self.q = queue.Queue()
        self.connected = threading.Event()
        self.client = None
        self.base = "%s/%s/" % (TOPIC_ROOT, code)
        self.t_out = self.base + my_id
        # ---- UDP 직접연결(P2P) 상태 ----
        self.usock = None
        self.my_cands = []
        self.peers = {}          # sid -> {"cands": [...], "addr": None, "last": 0.0}
        self.p2p_on = False
        self._stop = False

    def connect(self, timeout=7.0):
        try:
            import paho.mqtt.client as mqtt
        except Exception:
            return False
        cid = "yjbs-%s-%08x" % (self.my_id, random.getrandbits(32))
        try:
            c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid, protocol=mqtt.MQTTv311)
        except AttributeError:
            c = mqtt.Client(client_id=cid, protocol=mqtt.MQTTv311)

        def on_connect(client, userdata, flags, rc, *a):
            ok = (rc == 0) or (hasattr(rc, "is_failure") and not rc.is_failure)
            if ok:
                client.subscribe(self.base + "+", qos=1)
                self.connected.set()

        def on_message(client, userdata, msg):
            sid = msg.topic.rsplit("/", 1)[-1]
            if sid == self.my_id:
                return
            pl = bytes(msg.payload)
            if pl[:1] == b"U":
                self._on_cands(sid, pl[1:])
                return
            if pl[:1] == b"P":
                try:
                    client.publish(self.t_out, b"O" + pl[1:], qos=0)
                except Exception:
                    pass
                return
            self.q.put((sid, pl))

        c.on_connect = on_connect
        c.on_message = on_message
        c.reconnect_delay_set(1, 4)
        try:
            c.connect_async(self.host, self.port, keepalive=15)
            c.loop_start()
        except Exception:
            return False
        self.client = c
        if not self.connected.wait(timeout):
            self.close()
            return False
        if os.environ.get("BS_NO_P2P") != "1":
            self.start_p2p()
        return True

    # ---------------- UDP P2P ----------------
    def start_p2p(self):
        import socket
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.bind(("0.0.0.0", 0))
        except Exception:
            return
        self.usock = s
        self.p2p_on = True
        threading.Thread(target=self._p2p_setup, daemon=True).start()
        threading.Thread(target=self._udp_rx, daemon=True).start()
        threading.Thread(target=self._udp_punch, daemon=True).start()

    def _local_ip(self):
        import socket
        try:
            t = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            t.connect(("8.8.8.8", 80))
            ip = t.getsockname()[0]
            t.close()
            return ip
        except Exception:
            return None

    def _p2p_setup(self):
        import json
        import socket
        port = self.usock.getsockname()[1]
        lip = self._local_ip()
        self.my_cands = [[lip, port]] if lip else []
        self._stun_res = None
        self._stun_evt = threading.Event()
        threading.Thread(target=self._stun_job, daemon=True).start()
        # 후보를 MQTT 로 알린다: 로컬 후보는 즉시, STUN(공인주소) 후보가 생기면 갱신해서 계속 (연결될 때까지)
        while not self._stop:
            if self.client is not None and self.my_cands:
                try:
                    self.client.publish(self.t_out, b"U" + json.dumps(self.my_cands).encode(), qos=0)
                except Exception:
                    pass
            ok = self.p2p_all_ready()
            time.sleep(3.0 if ok else 0.7)

    def _stun_job(self):
        import socket
        results = []
        for srv in STUN_SERVERS:
            try:
                self._stun_tid = os.urandom(12)
                self._stun_res = None
                self._stun_evt.clear()
                req = struct.pack(">HHI", 0x0001, 0, 0x2112A442) + self._stun_tid
                self.usock.sendto(req, (socket.gethostbyname(srv[0]), srv[1]))
            except Exception:
                continue
            if self._stun_evt.wait(1.0) and self._stun_res:
                results.append(self._stun_res)
                if len(results) >= 2:
                    break
        if results:
            cands = [c for c in self.my_cands if c[0] != results[0][0]]
            for r in results:
                if list(r) not in cands:
                    cands.append(list(r))
            if len(results) == 2 and results[0][1] != results[1][1]:
                # 서버마다 포트가 다름 = 대칭 NAT. 다음 매핑 포트를 추정해서 후보에 추가
                d = results[1][1] - results[0][1]
                for k in (1, 2):
                    pp = results[1][1] + d * k
                    if 1024 < pp < 65536:
                        cands.append([results[1][0], pp])
                self.symmetric = True
            self.my_cands = cands

    def _on_cands(self, sid, body):
        import json
        try:
            c = [tuple(x) for x in json.loads(body.decode())]
        except Exception:
            return
        p = self.peers.setdefault(sid, {"cands": [], "addr": None, "last": 0.0})
        p["cands"] = c

    def _parse_stun(self, data):
        if len(data) >= 20 and data[0:2] == b"\x01\x01" and data[8:20] == getattr(self, "_stun_tid", b""):
            i = 20
            while i + 4 <= len(data):
                t, l = struct.unpack(">HH", data[i:i + 4])
                v = data[i + 4:i + 4 + l]
                if t == 0x0020 and l >= 8 and v[1] == 1:
                    port = struct.unpack(">H", v[2:4])[0] ^ 0x2112
                    ip = bytes(b ^ m for b, m in zip(v[4:8], b"\x21\x12\xa4\x42"))
                    self._stun_res = (".".join(str(x) for x in ip), port)
                    self._stun_evt.set()
                    return True
                if t == 0x0001 and l >= 8 and v[1] == 1:
                    self._stun_res = (".".join(str(x) for x in v[4:8]), struct.unpack(">H", v[2:4])[0])
                    self._stun_evt.set()
                    return True
                i += 4 + ((l + 3) & ~3)
        return False

    def _udp_rx(self):
        idb = self.my_id.encode()
        while not self._stop and self.usock is not None:
            try:
                data, addr = self.usock.recvfrom(2048)
            except Exception:
                if self._stop:
                    return
                time.sleep(0.01)
                continue
            if data[:1] != b"Y":
                self._parse_stun(data)
                continue
            if len(data) < 1 + 9 + 1:
                continue
            sid = data[1:10].decode(errors="ignore")
            if sid == self.my_id:
                continue
            pl = data[10:]
            p = self.peers.setdefault(sid, {"cands": [], "addr": None, "last": 0.0})
            p["addr"] = addr
            p["last"] = time.time()
            kind = pl[:1]
            if kind == b"K":                      # 펀칭 패킷: 답장
                try:
                    self.usock.sendto(b"Y" + idb + b"K", addr)
                except Exception:
                    pass
                continue
            if kind == b"P":                      # 핑: 즉시 답장
                try:
                    self.usock.sendto(b"Y" + idb + b"O" + pl[1:], addr)
                except Exception:
                    pass
                continue
            self.q.put((sid, pl))

    def _udp_punch(self):
        idb = self.my_id.encode()
        while not self._stop:
            now = time.time()
            for sid, p in list(self.peers.items()):
                fresh = p["addr"] is not None and now - p["last"] < 2.0
                if not fresh:
                    pub = [c for c in p["cands"] if not str(c[0]).startswith(("10.", "192.168.", "172."))]
                    for c in p["cands"]:
                        try:
                            self.usock.sendto(b"Y" + idb + b"K", (c[0], int(c[1])))
                        except Exception:
                            pass
                    if len(set(int(c[1]) for c in pub)) > 1:       # 상대가 대칭 NAT 로 보임
                        sc = p.get("scan", 0)
                        p["scan"] = (sc + 1) % 6
                        base = max(int(c[1]) for c in pub)
                        for off in range(-6 + sc * 8, 2 + sc * 8):
                            for c in pub[-1:]:
                                pt = base + off
                                if 1024 < pt < 65536:
                                    try:
                                        self.usock.sendto(b"Y" + idb + b"K", (c[0], pt))
                                    except Exception:
                                        pass
                else:
                    # 연결 유지(NAT 매핑)용
                    if now - p.get("ka", 0) > 1.0:
                        p["ka"] = now
                        try:
                            self.usock.sendto(b"Y" + idb + b"K", p["addr"])
                        except Exception:
                            pass
            time.sleep(0.1)

    def p2p_pending(self):
        """상대가 있는데 아직 UDP 직접연결이 안 된 상태인가 (로비에서 연결을 잠깐 기다릴 때 사용)."""
        if not self.p2p_on:
            return False
        return not self.p2p_all_ready()

    def p2p_all_ready(self):
        if not self.peers:
            return False
        now = time.time()
        return all(p["addr"] is not None and now - p["last"] < 2.0 for p in self.peers.values())

    def path_name(self):
        return "직접(P2P)" if self.p2p_on and self.p2p_all_ready() else "릴레이"

    def send(self, payload, reliable=False):
        if self.p2p_on and self.usock is not None and self.peers:
            now = time.time()
            all_fresh = True
            idb = self.my_id.encode()
            for sid, p in list(self.peers.items()):
                if p["addr"] is not None and now - p["last"] < 2.0:
                    try:
                        self.usock.sendto(b"Y" + idb + payload, p["addr"])
                    except Exception:
                        pass
                else:
                    all_fresh = False
            if all_fresh and not reliable:
                return
        if self.client is None:
            return
        try:
            self.client.publish(self.t_out, payload, qos=1 if reliable else 0)
        except Exception:
            pass

    def poll(self):
        out = []
        try:
            while True:
                out.append(self.q.get_nowait())
        except queue.Empty:
            pass
        return out

    def close(self):
        self._stop = True
        u, self.usock = self.usock, None
        if u is not None:
            try:
                u.close()
            except Exception:
                pass
        c, self.client = self.client, None
        if c is not None:
            try:
                c.loop_stop()
                c.disconnect()
            except Exception:
                pass


class LoopbackHub:
    """테스트용: 메모리 안에서 여러 세션을 잇는다. latency(초), loss(0~1)."""

    def __init__(self, latency=0.0, loss=0.0, seed=1):
        self.boxes = {}
        self.latency, self.loss = latency, loss
        self.jitter = float(os.environ.get("BS_JITTER", "0"))
        self.rng = random.Random(seed)

    def transport(self, my_id):
        self.boxes[my_id] = []
        return LoopbackTransport(self, my_id)


class LoopbackTransport:
    echoes = False

    def __init__(self, hub, my_id):
        self.hub, self.my_id = hub, my_id

    def connect(self, timeout=0):
        return True

    def send(self, payload, reliable=False):
        h = self.hub
        if not reliable and h.rng.random() < h.loss:
            return
        for oid, box in h.boxes.items():
            if oid != self.my_id:
                box.append((time.time() + h.latency + h.rng.random() * h.jitter, self.my_id, payload))

    def poll(self):
        box = self.hub.boxes[self.my_id]
        now = time.time()
        out, keep = [], []
        for t, sid, p in box:
            (out if t <= now else keep).append((t, sid, p))
        box[:] = keep
        return [(sid, p) for _, sid, p in out]

    def close(self):
        pass


def make_loopback_pair(latency=0.0, loss=0.0):
    hub = LoopbackHub(latency, loss)
    return hub.transport(HOST_ID), hub.transport("g%08x" % 1)


# ----------------------------------------------------------------------------
# 세션 (락스텝, 2~3명)
# ----------------------------------------------------------------------------
def delay_for_rtt(rtt_ms):
    """왕복 지연(ms) -> 입력 지연(틱). 편도 지연 + 여유."""
    import math
    return max(5, min(80, int(math.ceil((rtt_ms / 2.0 + 40.0) / (1000.0 / TICK_HZ))) + 1))


class Session:
    def __init__(self, transport, my_id, code="", n=2, host=False, seed=None):
        self.tr = transport
        self.my_id = my_id
        self.host = host
        self.pid = 0 if host else None
        self.n = n
        self.code = code
        self.seed = seed if seed is not None else random.getrandbits(32)
        self.D = 6
        self.ids = {my_id: 0} if host else {}      # 상대 id -> pid
        self.tick = 0
        self.local = {}
        self.remote = {}
        self.sent_upto = -1
        self.hashes = {}
        self.peer_hashes = {}
        self.desync_at = None
        self.started = False
        self.closed_reason = None
        self.last_rx = time.time()
        self.rtts = {}
        self.rtt_samples = {}
        self.acc = 0.0
        self.last_t = None
        self.stall_since = None
        self.next_ping = 0.0
        self.last_ctrl = 0.0
        self.over_ticks = 0
        self.last_resend = 0.0
        self.guests = []                            # (방장) 입장 순서의 id
        self.acked = set()
        self.measure_t0 = None
        self.ready = False
        self.last_draw = 0.0
        self.wait_t0 = None
        # ---- 방(대기실) 상태 ----
        self.title = "유준의 방"
        self.comp = 0              # 0 = 1대1 랜덤, 1 = 경쟁전(픽/밴)
        self.ver = 0               # 방 설정이 바뀔 때마다 +1 (참가자 준비가 풀림)
        self.my_ready = False
        self.host_ready = False
        self.guest_ready = {}      # sid -> bool (방장 기준)
        self.guest_seen = {}
        self.go = False
        self.last_m = 0.0
        self.m_dirty = True
        self.got_m = False
        self.m_rx = 0.0
        self.extra = []            # 픽/밴·로드아웃 등 부가 메시지 큐 (kind, body)
        self.pendD = None          # (적용 틱, 새 D)
        self.rtt_hist = {}         # sid -> 최근 핑 표본
        self.stall_marks = []
        self.last_dchg = 0.0
        self.last_adapt = 0.0

    @property
    def role(self):
        return "h" if self.host else "g"

    @property
    def rtt(self):
        v = [x for x in self.rtts.values() if x is not None]
        return max(v) if v else None

    # ---- 송신 ----
    def _tx(self, kind, body=b"", reliable=False):
        self.tr.send(kind + body, reliable)

    def send_inputs(self, k, window=16):
        n = min(window, k + 1)
        bits = bytes(self.local.get(k - n + 1 + i, 0) for i in range(n))
        self._tx(b"I", struct.pack("<IB", k, n) + bits)

    # ---- 수신 ----
    def pump(self):
        for sid, raw in self.tr.poll():
            if not raw:
                continue
            self.last_rx = time.time()
            try:
                self._on(sid, raw[:1], raw[1:])
            except Exception:
                pass

    def _on(self, sid, kind, body):
        if kind == b"J" and self.host:
            if sid not in self.guests and not self.started and len(self.guests) < self.n - 1:
                self.guests.append(sid)
                self.ids[sid] = len(self.guests)
                self.m_dirty = True
            if sid in self.guests:
                self.guest_seen[sid] = time.time()
                if len(body) >= 2:
                    self.guest_ready[sid] = bool(body[0]) and body[1] == (self.ver & 255)
        elif kind == b"M" and not self.host and not self.started:
            if len(body) >= 4:
                comp, ver, hr, ng = body[0], body[1], body[2], body[3]
                if ver != self.ver or comp != self.comp:
                    self.my_ready = False
                self.comp, self.ver, self.host_ready = comp, ver, bool(hr)
                self.title = body[4:].decode("utf-8", "ignore")[:24]
                self.got_m = True
                self.m_rx = time.time()
        elif kind in (b"B", b"L", b"K"):
            self.extra.append((kind, body))
        elif kind == b"S" and not self.host and not self.started:
            seed, d, n = struct.unpack("<IBB", body[:6])
            lst = [body[6 + 9 * i: 15 + 9 * i].decode() for i in range(n - 1)]
            if self.my_id not in lst:
                return                       # 방이 꽉 참 / 내 자리 없음
            if len(body) > 6 + 9 * (n - 1):
                self.comp = body[6 + 9 * (n - 1)]
            self.seed, self.D, self.n = seed, d, n
            self.pid = lst.index(self.my_id) + 1
            self.ids = {HOST_ID: 0}
            for i, g in enumerate(lst):
                if g != self.my_id:
                    self.ids[g] = i + 1
            self._tx(b"A", struct.pack("<B", self.pid), True)
            self._begin()
        elif kind == b"A" and self.host:
            self.acked.add(sid)
            if len(self.acked) >= self.n - 1:
                self._begin()
        elif kind == b"I":
            p = self.ids.get(sid)
            if p is None:
                return
            k, n = struct.unpack("<IB", body[:5])
            arr = body[5:5 + n]
            rem = self.remote.setdefault(p, {})
            for i, b in enumerate(arr):
                t = k - n + 1 + i
                if t >= 0 and t not in rem:
                    rem[t] = b
        elif kind == b"C":
            p = self.ids.get(sid)
            if p is None:
                return
            t, h = struct.unpack("<II", body[:8])
            self.peer_hashes.setdefault(p, {})[t] = h
            mine = self.hashes.get(t)
            if mine is not None and mine != h and self.desync_at is None:
                self.desync_at = t
        elif kind == b"P":
            self._tx(b"O", body)             # (MQTT 는 전송 계층이 즉시 처리)
        elif kind == b"O":
            (t0,) = struct.unpack("<d", body[:8])
            r = (time.time() - t0) * 1000.0
            old = self.rtts.get(sid)
            self.rtts[sid] = r if old is None else old * 0.8 + r * 0.2
            self.rtt_samples.setdefault(sid, []).append(r)
            h = self.rtt_hist.setdefault(sid, [])
            h.append(r)
            if len(h) > 24:
                del h[0]
        elif kind == b"D" and not self.host:
            t, nd = struct.unpack("<IB", body[:5])
            if t > self.tick:
                self.pendD = (t, nd)
        elif kind == b"Q":
            if self.host and not self.started:
                if sid in self.guests:       # 대기실에서 참가자가 나감
                    self.guests.remove(sid)
                    self.ids = {HOST_ID: 0}
                    for i, g in enumerate(self.guests):
                        self.ids[g] = i + 1
                    self.guest_ready.pop(sid, None)
                    self.guest_seen.pop(sid, None)
                    self.m_dirty = True
            else:
                self.closed_reason = "방장이 방을 닫았어요" if (not self.host and not self.started) else "상대가 방을 나갔어요"

    def _begin(self):
        if self.started:
            return
        self.started = True
        for t in range(self.D):
            self.local[t] = 0
            for p in range(self.n):
                if p != self.pid:
                    self.remote.setdefault(p, {})[t] = 0
        self.last_rx = time.time()

    # ---- 로비 단계 ----
    def lobby_tick(self):
        """방 참가/생성 핸드셰이크 진행. started 되면 True."""
        self.pump()
        now = time.time()
        if self.host and not self.started:
            # 대기실: 설정 방송 + 참가자 생존 확인
            for g in list(self.guests):
                if now - self.guest_seen.get(g, now) > 5.0:
                    self.guests.remove(g)
                    self.guest_ready.pop(g, None)
                    self.guest_seen.pop(g, None)
                    self.ids = {HOST_ID: 0}
                    for i, gg in enumerate(self.guests):
                        self.ids[gg] = i + 1
                    self.m_dirty = True
            if not self.go and now - self.last_m > 1.0 or self.m_dirty:
                self.last_m = now
                body = bytes([self.comp, self.ver & 255, 1 if self.host_ready else 0, len(self.guests)]) + self.title.encode("utf-8")[:60]
                self._tx(b"M", body, self.m_dirty)
                self.m_dirty = False
            if not self.go and self.host_ready and len(self.guests) >= self.n - 1 and \
                    all(self.guest_ready.get(g) for g in self.guests):
                self.go = True
        if self.host and not self.started and self.go:
            if len(self.guests) >= self.n - 1:
                # 모두 입장: 핑을 재서 입력 지연(D)을 정한다
                if self.wait_t0 is None:
                    self.wait_t0 = now
                pend = getattr(self.tr, "p2p_pending", lambda: False)()
                if pend and now - self.wait_t0 < 5.0:
                    return self.started          # UDP 직접연결 시도 중 (최대 5초)
                if self.measure_t0 is None:
                    self.measure_t0 = now
                    self.next_ping = 0.0
                if not self.ready:
                    if now >= self.next_ping:
                        self.next_ping = now + 0.12
                        self._tx(b"P", struct.pack("<d", now))
                    enough = all(len(self.rtt_samples.get(g, [])) >= 6 for g in self.guests)
                    if enough or (now - self.measure_t0 > 2.5 and any(self.rtt_samples.get(g) for g in self.guests)) or now - self.measure_t0 > 6.0:
                        worst = 0.0
                        for g in self.guests:
                            sm = sorted(self.rtt_samples.get(g, [120.0]))
                            worst = max(worst, sm[int(len(sm) * 0.75)] if sm else 120.0)
                        self.D = delay_for_rtt(worst)
                        self.ready = True
                elif now - self.last_ctrl > 0.5:
                    self.last_ctrl = now
                    body = struct.pack("<IBB", self.seed, self.D, self.n) + b"".join(g.encode() for g in self.guests) + bytes([self.comp])
                    self._tx(b"S", body, True)
        elif not self.host and not self.started:
            if now - self.last_ctrl > 0.6:
                self.last_ctrl = now
                self._tx(b"J", bytes([1 if self.my_ready else 0, self.ver & 255]), False)
            if self.got_m and now - self.m_rx > 8.0:
                self.closed_reason = "방장 연결이 끊겼어요"
        return self.started

    def close(self, notify=True):
        if notify and self.started and self.closed_reason is None:
            try:
                self._tx(b"Q", b"", True)
            except Exception:
                pass
            time.sleep(0.05)
        self.tr.close()

    # ---- 틱 진행 ----
    def can_step(self):
        t = self.tick
        if t not in self.local:
            return False
        for p in range(self.n):
            if p != self.pid and t not in self.remote.get(p, {}):
                return False
        return True

    def _apply_D(self):
        T, nd = self.pendD
        self.pendD = None
        if nd > self.D:
            if self.sent_upto < T + self.D - 1:
                self.send_inputs(T + self.D - 1, 24)
                self.sent_upto = T + self.D - 1
            for t in range(T + self.D, T + nd):
                self.local.setdefault(t, 0)
                for p in range(self.n):
                    if p != self.pid:
                        self.remote.setdefault(p, {}).setdefault(t, 0)
        self.D = nd

    def adapt(self, stalled_now):
        """(방장) 진행 중에도 핑 변동을 보고 입력 지연 D 를 조절한다. 양쪽이 같은 틱에 같이 바꾼다."""
        now = time.time()
        if stalled_now and self.stall_since is not None and now - self.stall_since > 0.15:
            if not self.stall_marks or now - self.stall_marks[-1] > 0.8:
                self.stall_marks.append(now)
        self.stall_marks = [x for x in self.stall_marks if now - x < 6.0]
        if not self.host or not self.started or self.pendD is not None or now - self.last_adapt < 0.5:
            return
        self.last_adapt = now
        worst = 0.0
        for g in self.guests:
            h = sorted(self.rtt_hist.get(g, []))
            if len(h) >= 6:
                worst = max(worst, h[int(len(h) * 0.9)])
        if worst <= 0:
            return
        tgt = delay_for_rtt(worst) + 1
        if len(self.stall_marks) >= 2:
            tgt = max(tgt, self.D + 3)
        tgt = max(5, min(80, tgt))
        up = tgt > self.D and (now - self.last_dchg > 1.5)
        down = tgt <= self.D - 3 and (now - self.last_dchg > 10.0) and not self.stall_marks
        if up or down:
            self.last_dchg = now
            T = self.tick + 150
            self.pendD = (T, tgt)
            self._tx(b"D", struct.pack("<IB", T, tgt), True)

    def advance(self, local_bits_now):
        if self.pendD is not None and self.tick >= self.pendD[0]:
            self._apply_D()
        tgt = self.tick + self.D
        if tgt not in self.local:
            self.local[tgt] = local_bits_now
        if tgt > self.sent_upto and (tgt % 2 == 0 or tgt - self.sent_upto >= 2):
            self.send_inputs(tgt)
            self.sent_upto = tgt
        return self.can_step()

    def bits_for_tick(self):
        t = self.tick
        out = []
        for p in range(self.n):
            out.append(self.local[t] if p == self.pid else self.remote[p][t])
        return out

    def finish_tick(self, world):
        t = self.tick
        self.local.pop(t - 40, None)
        for p in self.remote:
            self.remote[p].pop(t - 40, None)
        if t % 60 == 59:
            h = state_hash(world)
            self.hashes[t] = h
            self._tx(b"C", struct.pack("<II", t, h))
            for p, d in self.peer_hashes.items():
                ph = d.get(t)
                if ph is not None and ph != h and self.desync_at is None:
                    self.desync_at = t
            for old in [x for x in self.hashes if x < t - 600]:
                self.hashes.pop(old, None)
                for d in self.peer_hashes.values():
                    d.pop(old, None)
        self.tick += 1


def state_hash(world):
    sig = []
    for p in world.players:
        sig.append((int(p.pos.x * 50), int(p.pos.y * 50), int(p.hp * 10), bool(p.alive)))
    sig.append(int(world.time * 1000))
    sig.append(len(world.bullets))
    return zlib.crc32(repr(sig).encode()) & 0xFFFFFFFF


# ----------------------------------------------------------------------------
# 입력 (키 상태로 변환)
# ----------------------------------------------------------------------------
class _VKeys:
    def __init__(self, s):
        self.s = s

    def __getitem__(self, k):
        return k in self.s


def keys_from_bits(world, bits_list):
    kc = getattr(world, "key_config", {}) or {}
    K = pygame
    table = [
        ("p1", (K.K_w, K.K_s, K.K_a, K.K_d), (K.K_f, K.K_q, K.K_e)),
        ("p2", (K.K_UP, K.K_DOWN, K.K_LEFT, K.K_RIGHT), (K.K_DELETE, K.K_PAGEUP, K.K_PAGEDOWN)),
        ("p3", (K.K_g, K.K_b, K.K_v, K.K_n), (K.K_l, K.K_m, K.K_k)),
    ]
    s = set()
    for bits, (name, (u, d, l, r), dflt) in zip(bits_list, table):
        cfg = kc.get(name, {})
        if bits & B_UP: s.add(u)
        if bits & B_DOWN: s.add(d)
        if bits & B_LEFT: s.add(l)
        if bits & B_RIGHT: s.add(r)
        if bits & B_BLINK: s.add(cfg.get("blink", dflt[0]))
        if bits & B_Q: s.add(cfg.get("skill_q", dflt[1]))
        if bits & B_E: s.add(cfg.get("skill_e", dflt[2]))
    return _VKeys(s)


def local_bits():
    try:
        import touchui
        return touchui.get_local_bits()
    except Exception:
        return 0


# ----------------------------------------------------------------------------
# 한 프레임 실행 (brawl.py 매치 루프에서 호출)
# ----------------------------------------------------------------------------
def step_world(sess, world):
    """세션이 허락한 만큼 한 틱 시뮬레이션."""
    bl = sess.bits_for_tick()
    orig = pygame.key.get_pressed
    pygame.key.get_pressed = lambda: keys_from_bits(world, bl)
    try:
        world.fps = float(TICK_HZ)
        world.update(DT)
    finally:
        pygame.key.get_pressed = orig
    sess.finish_tick(world)


def run_frame(sess, world, screen, font, clock):
    """반환: 'run' | 'leave'"""
    now = time.perf_counter()
    if sess.last_t is None:
        sess.last_t = now
    elapsed = min(0.25, now - sess.last_t)
    sess.last_t = now
    sess.acc += elapsed * TICK_HZ

    if getattr(world, "cam_control", None) is None:
        world.cam_control = ("wasd", "arrows", "gvbn")[min(sess.pid or 0, 2)]
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            sess.close()
            return "leave"
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            sess.close()
            return "leave"

    sess.pump()
    t_now = time.time()
    if t_now >= sess.next_ping:
        sess.next_ping = t_now + 0.25
        sess._tx(b"P", struct.pack("<d", t_now))
    if sess.closed_reason:
        sess.close(notify=False)
        notice(screen, font, sess.closed_reason)
        return "leave"
    if t_now - sess.last_rx > 10.0:
        sess.close(notify=False)
        notice(screen, font, "상대와 연결이 끊겼어요 (10초 무응답)")
        return "leave"

    steps = 0
    stalled = False
    while sess.acc >= 1.0 and steps < 12:
        if not sess.advance(local_bits()):
            stalled = True
            break
        step_world(sess, world)
        sess.acc -= 1.0
        steps += 1
        if world.state == "match_over":
            sess.over_ticks += 1
    sess.adapt(stalled)
    if stalled:
        sess.acc = min(sess.acc, 3.0)
        if t_now - sess.last_resend > 0.1 and sess.sent_upto >= 0:
            sess.last_resend = t_now
            sess.send_inputs(sess.sent_upto, min(250, 2 * sess.D + 24))
        if sess.stall_since is None:
            sess.stall_since = t_now
    else:
        sess.stall_since = None
    if world.state == "match_over" and sess.over_ticks > 180:
        sess.close()
        return "leave"

    # 뒤처졌으면(틱이 밀림) 이번 프레임 그리기는 건너뛰어 따라잡는다 (단, 0.12초 넘게 안 그리진 않음)
    if sess.acc >= 2.0 and (time.time() - sess.last_draw) < 0.12:
        return "run"
    sess.last_draw = time.time()
    # 그리기 (그리기에서 쓰는 random 이 시뮬레이션 난수열을 건드리지 않게 보존)
    st = random.getstate()
    screen.fill((0, 0, 0))
    world.draw()
    random.setstate(st)
    draw_hud(sess, world, screen, font, stalled)
    pygame.display.flip()
    clock.tick(TICK_HZ * 2)
    return "run"


def _my_fighter(sess, world):
    ctrl = ("wasd", "arrows", "gvbn")[min(sess.pid or 0, 2)]
    best = None
    for p in getattr(world, "players", []):
        if getattr(p, "control", None) == ctrl and getattr(p, "alive", False):
            best = p
    return best


def draw_hud(sess, world, screen, font, stalled):
    W, H = screen.get_size()
    me = None
    try:
        me = _my_fighter(sess, world)
        if me is not None:
            col = (90, 170, 255) if me.team == 0 else ((255, 110, 110) if me.team == 1 else (120, 230, 120))
            x, y = int(me.pos.x), int(me.pos.y)
            r = int(getattr(me, "radius", 20))
            pygame.draw.circle(screen, col, (x, y), r + 10, 4)
            ty = y - r - 40
            pygame.draw.polygon(screen, col, [(x - 15, ty - 16), (x + 15, ty - 16), (x, ty + 8)])
            pygame.draw.polygon(screen, (0, 0, 0), [(x - 15, ty - 16), (x + 15, ty - 16), (x, ty + 8)], 2)
            lab = font.render("나 (P%d)" % ((sess.pid or 0) + 1), True, (255, 255, 255))
            bgs = pygame.Surface((lab.get_width() + 10, lab.get_height() + 4), pygame.SRCALPHA)
            bgs.fill((0, 0, 0, 170))
            screen.blit(bgs, (x - bgs.get_width() // 2, ty - 16 - bgs.get_height() - 2))
            screen.blit(lab, (x - lab.get_width() // 2, ty - 16 - lab.get_height()))
    except Exception:
        pass
    _h = sorted(x for v in sess.rtt_hist.values() for x in v[-9:])
    if _h:
        ping = "핑 %dms (변동 %d) · 지연 %dms" % (int(_h[len(_h) // 2]), int(_h[-1] - _h[0]), int(sess.D * 1000 / TICK_HZ))
    else:
        ping = "핑 --" if sess.rtt is None else "핑 %dms" % int(sess.rtt)
    pn = getattr(sess.tr, "path_name", None)
    if pn:
        ping += " · " + pn()
    who = "나=P%d%s" % ((sess.pid or 0) + 1, "(방장·파랑)" if sess.host else "(참가자·빨강)")
    txt = font.render("%s · 방코드 %s · %s" % (who, sess.code, ping), True, (255, 255, 255))
    bg = pygame.Surface((txt.get_width() + 20, txt.get_height() + 8), pygame.SRCALPHA)
    bg.fill((0, 0, 0, 150))
    screen.blit(bg, (W // 2 - bg.get_width() // 2, 4))
    screen.blit(txt, (W // 2 - txt.get_width() // 2, 8))
    if stalled and sess.stall_since and time.time() - sess.stall_since > 0.35:
        m = font.render("상대 입력 기다리는 중…", True, (255, 220, 120))
        screen.blit(m, (W // 2 - m.get_width() // 2, 60))
    if sess.desync_at is not None:
        m = font.render("⚠ 동기화가 어긋났어요 (ESC로 나가서 다시 만들어주세요)", True, (255, 110, 110))
        screen.blit(m, (W // 2 - m.get_width() // 2, 96))


# ----------------------------------------------------------------------------
# 로비 UI (방 만들기 / 방 참가) — 터치·마우스·키보드 모두 가능
# ----------------------------------------------------------------------------
def _fonts(font):
    try:
        big = pygame.font.SysFont("malgungothic", 64, bold=True)
        mid = pygame.font.SysFont("malgungothic", 40, bold=True)
        small = pygame.font.SysFont("malgungothic", 28)
    except Exception:
        big = mid = small = font
    return big, mid, small


def notice(screen, font, text, secs=2.2):
    big, mid, small = _fonts(font)
    W, H = screen.get_size()
    t0 = time.time()
    clk = pygame.time.Clock()
    while time.time() - t0 < secs:
        for ev in pygame.event.get():
            if ev.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                return
        screen.fill((10, 14, 28))
        m = mid.render(text, True, (255, 230, 160))
        screen.blit(m, (W // 2 - m.get_width() // 2, H // 2 - m.get_height() // 2))
        pygame.display.flip()
        clk.tick(30)


class _Btn:
    def __init__(self, rect, label, key):
        self.rect, self.label, self.key = pygame.Rect(rect), label, key


def _draw_btn(screen, f, b, col=(40, 52, 96), border=(130, 160, 255)):
    pygame.draw.rect(screen, col, b.rect, border_radius=18)
    pygame.draw.rect(screen, border, b.rect, 3, border_radius=18)
    t = f.render(b.label, True, (255, 255, 255))
    screen.blit(t, (b.rect.centerx - t.get_width() // 2, b.rect.centery - t.get_height() // 2))


# ======================= 방 목록(디렉터리) =======================
DIR_TOPIC = "yjbs1r/"
DIR_BROKERS = (0, 1)         # 방 목록은 이 두 브로커에 동시에 올리고 동시에 읽는다


class RoomDir:
    """공개 MQTT 의 retained 메시지로 '현재 열린 방' 목록을 공유. (내 서버 없음)"""

    def __init__(self):
        self.clients = []
        self.rooms = {}            # code -> dict(t,m,n,max, seen)
        self.lock = threading.Lock()
        self.my_code = None

    def start(self):
        try:
            import paho.mqtt.client as mqtt
        except Exception:
            return False
        for bi in DIR_BROKERS:
            host, port = BROKERS[bi]
            cid = "yjbsd-%08x" % random.getrandbits(32)
            try:
                c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid, protocol=mqtt.MQTTv311)
            except AttributeError:
                c = mqtt.Client(client_id=cid, protocol=mqtt.MQTTv311)

            def on_connect(client, userdata, flags, rc, *a):
                try:
                    client.subscribe(DIR_TOPIC + "+", qos=0)
                except Exception:
                    pass

            def on_message(client, userdata, msg):
                code = msg.topic.rsplit("/", 1)[-1]
                pl = bytes(msg.payload)
                with self.lock:
                    if not pl:
                        self.rooms.pop(code, None)
                        return
                    try:
                        import json
                        d = json.loads(pl.decode("utf-8"))
                    except Exception:
                        return
                    if msg.retain and abs(time.time() - d.get("ts", 0)) > 30:
                        return                      # 오래된(죽은) 방
                    d["seen"] = time.time()
                    self.rooms[code] = d

            c.on_connect = on_connect
            c.on_message = on_message
            c.reconnect_delay_set(1, 5)
            try:
                c.connect_async(host, port, keepalive=15)
                c.loop_start()
                self.clients.append(c)
            except Exception:
                pass
        return bool(self.clients)

    def publish(self, code, title, comp, n, nmax):
        import json
        pl = json.dumps({"t": title, "m": comp, "n": n, "x": nmax, "ts": time.time()}, ensure_ascii=False).encode("utf-8")
        self.my_code = code
        for c in self.clients:
            try:
                c.publish(DIR_TOPIC + code, pl, qos=0, retain=True)
            except Exception:
                pass

    def clear(self):
        if self.my_code:
            for c in self.clients:
                try:
                    c.publish(DIR_TOPIC + self.my_code, b"", qos=0, retain=True)
                except Exception:
                    pass
            self.my_code = None

    def list(self):
        now = time.time()
        with self.lock:
            for k in [k for k, v in self.rooms.items() if now - v["seen"] > 14.0 and k != self.my_code]:
                self.rooms.pop(k, None)
            out = [(k, dict(v)) for k, v in self.rooms.items()]
        out.sort(key=lambda kv: -kv[1].get("ts", 0))
        return out

    def stop(self):
        self.clear()
        time.sleep(0.05)
        for c in self.clients:
            try:
                c.loop_stop()
                c.disconnect()
            except Exception:
                pass
        self.clients = []


# ======================= 경쟁전 픽/밴 · 로드아웃 동기화 =======================
COMP = None          # brawl.py 의 픽밴 화면이 이 객체를 보고 온라인 동작을 한다


class CompNet:
    def __init__(self, sess):
        self.s = sess
        self.my_team = 0 if sess.host else 1
        self.seq = 0
        self.seen = set()
        self.picks = []
        self.lo = None
        self.last_ka = 0.0
        self.last_lo = 0.0

    def _drain(self):
        self.s.pump()
        ex, self.s.extra = self.s.extra, []
        for kind, body in ex:
            if kind == b"B" and len(body) >= 2:
                if body[0] not in self.seen:
                    self.seen.add(body[0])
                    self.picks.append(body[1:].decode("utf-8", "ignore"))
            elif kind == b"L":
                try:
                    import json
                    self.lo = json.loads(body.decode("utf-8"))
                except Exception:
                    pass

    @property
    def first_picker(self):
        return (self.s.seed >> 7) & 1

    def my_turn(self, phase, cur):
        if phase == 0:
            return self.my_team == 0
        if phase == 1:
            return self.my_team == 1
        if phase == 3:
            return cur == self.my_team
        return False

    def send_pick(self, arch):
        self.seq = (self.seq + 1) & 255
        self.s._tx(b"B", bytes([self.seq]) + arch.encode("utf-8"), True)

    def pop_picks(self):
        self._drain()
        out, self.picks = self.picks, []
        return out

    def keepalive(self):
        now = time.time()
        if now - self.last_ka > 1.0:
            self.last_ka = now
            self.s._tx(b"P", struct.pack("<d", now))

    def dead(self):
        self._drain()
        return self.s.closed_reason is not None

    def exchange_loadouts(self, screen, font, loadouts):
        import json
        big, mid, small = _fonts(font)
        W, H = screen.get_size()
        mine = json.loads(json.dumps(loadouts[self.my_team]))
        loadouts[self.my_team] = mine
        clk = pygame.time.Clock()
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
                    return None
            now = time.time()
            if now - self.last_lo > 0.7:
                self.last_lo = now
                self.s._tx(b"L", json.dumps(mine).encode("utf-8"), True)
            self.keepalive()
            self._drain()
            if self.s.closed_reason:
                notice(screen, font, self.s.closed_reason)
                return None
            if self.lo is not None:
                # 내 쪽이 상대에게 확실히 갔는지 잠깐 더 보낸다
                for _ in range(3):
                    self.s._tx(b"L", json.dumps(mine).encode("utf-8"), True)
                    time.sleep(0.03)
                loadouts[1 - self.my_team] = self.lo
                return loadouts
            screen.fill((10, 14, 28))
            m = mid.render("상대가 로드아웃 고르는 중" + "." * (1 + int(now * 2) % 3), True, (255, 230, 150))
            screen.blit(m, (W // 2 - m.get_width() // 2, H // 2 - 20))
            pygame.display.flip()
            clk.tick(30)


# ======================= 로비 (방 목록 / 방 만들기 / 대기실) =======================
class _Btn:
    def __init__(self, rect, label, key):
        self.rect, self.label, self.key = pygame.Rect(rect), label, key


def _draw_btn(screen, f, b, col=(40, 52, 96), border=(130, 160, 255)):
    pygame.draw.rect(screen, col, b.rect, border_radius=18)
    pygame.draw.rect(screen, border, b.rect, 3, border_radius=18)
    t = f.render(b.label, True, (255, 255, 255))
    screen.blit(t, (b.rect.centerx - t.get_width() // 2, b.rect.centery - t.get_height() // 2))


def _clip(f, text, maxw):
    if f.size(text)[0] <= maxw:
        return text
    while text and f.size(text + "…")[0] > maxw:
        text = text[:-1]
    return text + "…"


TITLE_PRESETS = ["빠르게 한판", "초보 환영", "고수만 오세요", "친선전", "랭크 연습", "심심해서 만듦"]


def lobby(screen, font):
    """온라인 방 목록 / 방 만들기 / 대기실. 모두 준비되면 started 된 Session, 취소 시 None."""
    big, mid, small = _fonts(font)
    W, H = screen.get_size()
    clk = pygame.time.Clock()
    state = "menu"      # menu | list | join | room | title
    code_in = ""
    sess = None
    msg = ""
    joined_at = None
    rdir = None
    last_pub = 0.0
    list_scroll = 0
    title_buf = ""
    tx0 = None

    back_btn = _Btn((40, 40, 220, 90), "← 뒤로", "back")
    btns_menu = [
        _Btn((W // 2 - 400, 300, 800, 130), "방 만들기", "host"),
        _Btn((W // 2 - 400, 460, 800, 130), "열린 방 목록 (바로 입장)", "list"),
        _Btn((W // 2 - 400, 620, 800, 110), "방 코드로 참가", "join"),
    ]
    pad = []
    kx0, ky0, kw, kh, gap = W // 2 - 270, 330, 160, 110, 10
    for i, k in enumerate(["1", "2", "3", "4", "5", "6", "7", "8", "9", "⌫", "0", "참가"]):
        r, c = divmod(i, 3)
        pad.append(_Btn((kx0 + c * (kw + gap), ky0 + r * (kh + gap), kw, kh), k, k))

    def screen_msg(t):
        screen.fill((10, 14, 28))
        m = mid.render(t, True, (200, 220, 255))
        screen.blit(m, (W // 2 - m.get_width() // 2, H // 2))
        pygame.display.flip()
        pygame.event.pump()

    def ensure_dir():
        nonlocal rdir
        if rdir is None:
            rdir = RoomDir()
            rdir.start()

    def start_host():
        nonlocal sess, msg, state, last_pub
        screen_msg("가장 빠른 릴레이 찾는 중…")
        order, res = probe_brokers()
        for bi in order:
            if res.get(bi, 99) >= 99:
                continue
            host, port = BROKERS[bi]
            first = random.choice({0: "0123", 1: "456", 2: "789"}[bi])
            code = first + "".join(random.choice("0123456789") for _ in range(5))
            tr = MqttTransport(host, port, code, HOST_ID)
            screen_msg("서버(릴레이) 연결 중… " + host)
            if tr.connect():
                sess = Session(tr, HOST_ID, code, n=2, host=True)
                sess.title = "유준의 방"
                sess.host_ready = False
                ensure_dir()
                last_pub = 0.0
                state = "room"
                return
        msg = "인터넷 연결을 확인해 주세요 (공개 릴레이에 접속 실패)"

    def start_join(code):
        nonlocal sess, msg, state, joined_at, code_in
        host, port = BROKERS[broker_index_for_code(code)]
        my_id = "g%08x" % random.getrandbits(32)
        tr = MqttTransport(host, port, code, my_id)
        screen_msg("방에 접속 중… " + host)
        if tr.connect():
            sess = Session(tr, my_id, code, n=2, host=False)
            state = "room"
            joined_at = time.time()
            code_in = code
            return
        msg = "접속 실패 — 인터넷을 확인해 주세요"

    def leave_room():
        nonlocal sess, joined_at
        if sess is not None:
            try:
                if not sess.started:
                    sess._tx(b"Q", b"", True)
                    time.sleep(0.08)
            except Exception:
                pass
            sess.close(False)
            sess = None
        if rdir is not None and rdir.my_code:
            rdir.clear()
        joined_at = None

    def room_buttons():
        B = {}
        B["mode1"] = _Btn((W // 2 - 400, 470, 390, 100), "1대1 랜덤", "mode1")
        B["mode2"] = _Btn((W // 2 + 10, 470, 390, 100), "경쟁전 (픽/밴)", "mode2")
        B["title"] = _Btn((W // 2 + 170, 250, 230, 80), "제목 변경", "title")
        B["ready"] = _Btn((W // 2 - 300, 850, 600, 130), "준비", "ready")
        return B

    def close_all():
        leave_room()
        if rdir is not None:
            rdir.stop()

    while True:
        mpos = None
        key_in = None
        wheel = 0
        text_in = ""
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                close_all()
                return None
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                mpos = ev.pos
            if ev.type == pygame.MOUSEWHEEL:
                wheel -= ev.y
            if ev.type == pygame.TEXTINPUT:
                text_in += ev.text
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    key_in = "back"
                elif ev.key == pygame.K_BACKSPACE:
                    key_in = "⌫"
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    key_in = "참가"
                elif state == "join" and pygame.K_0 <= ev.key <= pygame.K_9:
                    key_in = chr(ev.key)
        # ------- 터치/클릭 -------
        rows = []
        if state == "list":
            rooms = rdir.list() if rdir else []
            vis = 6
            list_scroll = max(0, min(list_scroll + wheel, max(0, len(rooms) - vis)))
            for i, (code, d) in enumerate(rooms[list_scroll:list_scroll + vis]):
                rows.append((_Btn((W // 2 - 600, 240 + i * 118, 1200, 104), "", code), code, d))
        rb = room_buttons() if state == "room" else {}
        if mpos is not None:
            if back_btn.rect.collidepoint(mpos):
                key_in = "back"
            elif state == "menu":
                for b in btns_menu:
                    if b.rect.collidepoint(mpos):
                        key_in = b.key
            elif state == "join":
                for b in pad:
                    if b.rect.collidepoint(mpos):
                        key_in = b.key
            elif state == "list":
                for b, code, d in rows:
                    if b.rect.collidepoint(mpos):
                        key_in = "enter:" + code
                if pygame.Rect(W // 2 - 600, H - 150, 560, 90).collidepoint(mpos):
                    key_in = "join"
                if pygame.Rect(W // 2 + 40, H - 150, 560, 90).collidepoint(mpos):
                    key_in = "refresh"
            elif state == "room":
                for k, b in rb.items():
                    if k in ("mode1", "mode2", "title") and not (sess and sess.host):
                        continue
                    if b.rect.collidepoint(mpos):
                        key_in = k
            elif state == "title":
                for i, t in enumerate(TITLE_PRESETS):
                    r = pygame.Rect(W // 2 - 600 + (i % 3) * 405, 520 + (i // 3) * 100, 390, 84)
                    if r.collidepoint(mpos):
                        key_in = "preset:" + t
                if pygame.Rect(W // 2 - 300, 740, 280, 100).collidepoint(mpos):
                    key_in = "kbd"
                if pygame.Rect(W // 2 + 20, 740, 280, 100).collidepoint(mpos):
                    key_in = "참가"

        # ------- 상태 전이 -------
        if key_in == "back":
            if state == "title":
                state = "room"
                try:
                    pygame.key.stop_text_input()
                except Exception:
                    pass
            elif state == "room":
                leave_room()
                state, msg, code_in = "menu", "", ""
            elif state in ("list", "join"):
                state, msg, code_in = "menu", "", ""
            else:
                close_all()
                return None
        elif state == "menu":
            if key_in == "host":
                msg = ""
                start_host()
            elif key_in == "list":
                ensure_dir()
                state, msg, list_scroll = "list", "", 0
            elif key_in == "join":
                state, msg, code_in = "join", "", ""
        elif state == "list":
            if key_in == "join":
                state, msg, code_in = "join", "", ""
            elif key_in and key_in.startswith("enter:"):
                start_join(key_in[6:])
            elif key_in == "refresh":
                list_scroll = 0
        elif state == "join":
            if key_in == "⌫":
                code_in = code_in[:-1]
            elif key_in == "참가":
                if len(code_in) == 6:
                    start_join(code_in)
                else:
                    msg = "6자리 코드를 입력해 주세요"
            elif key_in and key_in.isdigit() and len(code_in) < 6:
                code_in += key_in
                msg = ""
        elif state == "room" and sess is not None:
            if key_in == "ready":
                if sess.host:
                    sess.host_ready = not sess.host_ready
                    sess.m_dirty = True
                else:
                    sess.my_ready = not sess.my_ready
            elif sess.host and key_in in ("mode1", "mode2"):
                nm = 0 if key_in == "mode1" else 1
                if nm != sess.comp:
                    sess.comp = nm
                    sess.ver += 1
                    sess.host_ready = False
                    sess.guest_ready.clear()
                    sess.m_dirty = True
            elif sess.host and key_in == "title":
                state = "title"
                title_buf = sess.title
                try:
                    pygame.key.start_text_input()
                except Exception:
                    pass
        elif state == "title" and sess is not None:
            if key_in and key_in.startswith("preset:"):
                title_buf = key_in[7:]
            elif key_in == "⌫":
                title_buf = title_buf[:-1]
            elif key_in == "kbd":
                try:
                    pygame.key.start_text_input()
                except Exception:
                    pass
            elif key_in == "참가":
                t = title_buf.strip()[:20] or "유준의 방"
                sess.title = t
                sess.ver += 1
                sess.host_ready = False
                sess.guest_ready.clear()
                sess.m_dirty = True
                state = "room"
                last_pub = 0.0
                try:
                    pygame.key.stop_text_input()
                except Exception:
                    pass
            if text_in:
                title_buf = (title_buf + text_in)[:20]

        # ------- 방 진행 -------
        if state in ("room", "title") and sess is not None:
            if sess.lobby_tick():
                if rdir is not None:
                    rdir.stop()
                return sess
            if sess.closed_reason:
                msg = sess.closed_reason
                leave_room()
                state, code_in = "list", ""
                ensure_dir()
            elif not sess.host and not sess.got_m and joined_at and time.time() - joined_at > 15:
                msg = "방을 못 찾았어요. 방이 닫혔을 수 있어요"
                leave_room()
                state = "list"
                ensure_dir()
            if sess is not None and sess.host and rdir is not None and time.time() - last_pub > 4.0:
                last_pub = time.time()
                rdir.publish(sess.code, sess.title, sess.comp, 1 + len(sess.guests), sess.n)

        # ------- 그리기 -------
        screen.fill((10, 14, 28))
        _draw_btn(screen, small, back_btn, (50, 30, 40), (220, 120, 140))
        ttl = big.render("온라인 대전", True, (255, 220, 120))
        screen.blit(ttl, (W // 2 - ttl.get_width() // 2, 70))
        if state == "menu":
            for b in btns_menu:
                _draw_btn(screen, mid, b)
            sub = small.render("서버 없이 공개 릴레이 + 직접연결(P2P) · 방 제목/준비/경쟁전 지원", True, (150, 170, 210))
            screen.blit(sub, (W // 2 - sub.get_width() // 2, 200))
        elif state == "list":
            if not rows:
                e = mid.render("열린 방이 없어요  (직접 만들어 보세요)", True, (170, 180, 210))
                screen.blit(e, (W // 2 - e.get_width() // 2, 420))
            for b, code, d in rows:
                full = d.get("n", 1) >= d.get("x", 2)
                pygame.draw.rect(screen, (40, 52, 96) if not full else (45, 45, 55), b.rect, border_radius=16)
                pygame.draw.rect(screen, (130, 160, 255) if not full else (90, 90, 100), b.rect, 3, border_radius=16)
                t = mid.render(_clip(mid, d.get("t", "방"), 760), True, (255, 255, 255))
                screen.blit(t, (b.rect.x + 30, b.rect.y + 12))
                mt = "경쟁전" if d.get("m") else "1대1 랜덤"
                s2 = small.render("%s · %d/%d명 · 코드 %s" % (mt, d.get("n", 1), d.get("x", 2), code), True, (190, 210, 255))
                screen.blit(s2, (b.rect.x + 30, b.rect.y + 62))
                tag = small.render("입장" if not full else "가득 참", True, (140, 255, 160) if not full else (200, 120, 120))
                screen.blit(tag, (b.rect.right - tag.get_width() - 30, b.rect.centery - tag.get_height() // 2))
            _draw_btn(screen, small, _Btn((W // 2 - 600, H - 150, 560, 90), "방 코드로 참가", ""))
            _draw_btn(screen, small, _Btn((W // 2 + 40, H - 150, 560, 90), "새로고침", ""), (40, 70, 70), (130, 220, 200))
        elif state == "join":
            shown = (code_in + "·" * (6 - len(code_in)))
            c = big.render(" ".join(shown), True, (255, 255, 255))
            screen.blit(c, (W // 2 - c.get_width() // 2, 190))
            for b in pad:
                _draw_btn(screen, mid, b, (70, 110, 70) if b.key == "참가" else (40, 52, 96))
        elif state == "room" and sess is not None:
            host = sess.host
            rb = room_buttons()
            t = big.render(_clip(big, sess.title, 900), True, (255, 255, 255))
            screen.blit(t, (W // 2 - t.get_width() // 2 - (100 if host else 0), 235))
            if host:
                _draw_btn(screen, small, rb["title"], (60, 60, 110))
            cd = small.render("방 코드 %s" % sess.code, True, (160, 180, 230))
            screen.blit(cd, (W // 2 - cd.get_width() // 2, 345))
            # 모드
            for k in ("mode1", "mode2"):
                active = (sess.comp == (0 if k == "mode1" else 1))
                col = (70, 130, 90) if active else (35, 40, 70)
                bd = (150, 255, 180) if active else (90, 100, 150)
                if not host and not active:
                    col, bd = (28, 30, 50), (60, 66, 100)
                _draw_btn(screen, mid, rb[k], col, bd)
            hint = small.render("방장이 모드를 정해요" if not host else "경쟁전: 룰렛 → 밴 3 → 픽 3:3 → 로드아웃", True, (150, 170, 210))
            screen.blit(hint, (W // 2 - hint.get_width() // 2, 590))
            # 참가자
            n_in = 1 + (len(sess.guests) if host else 1)
            g_ready = (all(sess.guest_ready.get(g) for g in sess.guests) and len(sess.guests) > 0) if host else sess.my_ready
            h_ready = sess.host_ready
            rows2 = [("방장", True, h_ready)]
            if host:
                if sess.guests:
                    rows2.append(("참가자", True, g_ready))
                else:
                    rows2.append(("참가자", False, False))
            else:
                rows2.append(("나(참가자)", True, sess.my_ready))
            for i, (nm, here, rd) in enumerate(rows2):
                r = pygame.Rect(W // 2 - 400, 650 + i * 90, 800, 76)
                pygame.draw.rect(screen, (30, 36, 66), r, border_radius=14)
                pygame.draw.rect(screen, (90, 100, 160), r, 2, border_radius=14)
                a = small.render(nm + (" (나)" if (i == 0 and host) or (i == 1 and not host and False) else ""), True, (255, 255, 255))
                screen.blit(a, (r.x + 24, r.centery - a.get_height() // 2))
                if here:
                    st = small.render("준비 완료" if rd else "대기 중", True, (140, 255, 160) if rd else (255, 230, 150))
                else:
                    dots = "." * (1 + int(time.time() * 2) % 3)
                    st = small.render("기다리는 중" + dots, True, (170, 170, 190))
                screen.blit(st, (r.right - st.get_width() - 24, r.centery - st.get_height() // 2))
            pn = getattr(sess.tr, "path_name", None)
            if pn and (sess.guests or not host):
                pth = pn()
                ps = small.render("연결: " + pth + ("  (빠름)" if "P2P" in pth else "  (느림 · 직접연결 시도 중…)"), True,
                                  (140, 255, 160) if "P2P" in pth else (255, 200, 130))
                screen.blit(ps, (W // 2 - ps.get_width() // 2, 1030))
            mine_ready = sess.host_ready if host else sess.my_ready
            can = host or sess.got_m
            lab = ("준비 취소" if mine_ready else "준비") if can else "방 정보 받는 중…"
            if host and not sess.guests:
                lab = "준비 (참가자 기다리는 중)" if not mine_ready else "준비 취소"
            _draw_btn(screen, mid, _Btn(rb["ready"].rect, lab, ""), (150, 80, 40) if mine_ready else (60, 130, 70),
                      (255, 200, 140) if mine_ready else (160, 255, 180))
            if mine_ready and not sess.go:
                w2 = small.render("상대도 준비하면 바로 시작돼요", True, (255, 230, 150))
                screen.blit(w2, (W // 2 - w2.get_width() // 2, 990))
            elif sess.go:
                w2 = small.render("연결 확인 중… 곧 시작!", True, (150, 255, 190))
                screen.blit(w2, (W // 2 - w2.get_width() // 2, 990))
        elif state == "title":
            t = mid.render("방 제목", True, (255, 220, 120))
            screen.blit(t, (W // 2 - t.get_width() // 2, 250))
            box = pygame.Rect(W // 2 - 600, 320, 1200, 110)
            pygame.draw.rect(screen, (22, 28, 54), box, border_radius=14)
            pygame.draw.rect(screen, (130, 160, 255), box, 3, border_radius=14)
            tb = mid.render(title_buf + ("|" if int(time.time() * 2) % 2 == 0 else ""), True, (255, 255, 255))
            screen.blit(tb, (box.x + 24, box.centery - tb.get_height() // 2))
            h2 = small.render("키보드로 입력하거나 아래에서 골라요 (최대 20자)", True, (150, 170, 210))
            screen.blit(h2, (W // 2 - h2.get_width() // 2, 450))
            for i, tt in enumerate(TITLE_PRESETS):
                _draw_btn(screen, small, _Btn((W // 2 - 600 + (i % 3) * 405, 520 + (i // 3) * 100, 390, 84), tt, ""))
            _draw_btn(screen, small, _Btn((W // 2 - 300, 740, 280, 100), "키보드 열기", ""), (50, 60, 90), (130, 160, 255))
            _draw_btn(screen, mid, _Btn((W // 2 + 20, 740, 280, 100), "확인", ""), (60, 130, 70), (160, 255, 180))
        if msg:
            m = small.render(msg, True, (255, 130, 130))
            screen.blit(m, (W // 2 - m.get_width() // 2, H - 60))
        pygame.display.flip()
        clk.tick(30)
