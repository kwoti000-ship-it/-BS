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
        t_end = time.time() + 40
        while not self._stop and time.time() < t_end:
            if self.client is not None and self.my_cands:
                try:
                    self.client.publish(self.t_out, b"U" + json.dumps(self.my_cands).encode(), qos=0)
                except Exception:
                    pass
            time.sleep(0.7)

    def _stun_job(self):
        import socket
        for srv in STUN_SERVERS:
            try:
                self._stun_tid = os.urandom(12)
                req = struct.pack(">HHI", 0x0001, 0, 0x2112A442) + self._stun_tid
                self.usock.sendto(req, (socket.gethostbyname(srv[0]), srv[1]))
            except Exception:
                continue
            if self._stun_evt.wait(1.0):
                break
        if self._stun_res:
            port = self.usock.getsockname()[1] if self.usock else 0
            self.my_cands = [c for c in self.my_cands if c[0] != self._stun_res[0]] + [list(self._stun_res)]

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
                    for c in p["cands"]:
                        try:
                            self.usock.sendto(b"Y" + idb + b"K", (c[0], int(c[1])))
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
                box.append((time.time() + h.latency, self.my_id, payload))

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
    return max(5, min(30, int(math.ceil((rtt_ms / 2.0 + 25.0) / (1000.0 / TICK_HZ))) + 1))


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
        elif kind == b"S" and not self.host and not self.started:
            seed, d, n = struct.unpack("<IBB", body[:6])
            lst = [body[6 + 9 * i: 15 + 9 * i].decode() for i in range(n - 1)]
            if self.my_id not in lst:
                return                       # 방이 꽉 참 / 내 자리 없음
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
        elif kind == b"Q":
            self.closed_reason = "상대가 방을 나갔어요"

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
                    if enough or now - self.measure_t0 > 2.5:
                        worst = 0.0
                        for g in self.guests:
                            sm = sorted(self.rtt_samples.get(g, [120.0]))
                            worst = max(worst, sm[int(len(sm) * 0.75)] if sm else 120.0)
                        self.D = delay_for_rtt(worst)
                        self.ready = True
                elif now - self.last_ctrl > 0.5:
                    self.last_ctrl = now
                    body = struct.pack("<IBB", self.seed, self.D, self.n) + b"".join(g.encode() for g in self.guests)
                    self._tx(b"S", body, True)
        elif not self.host and not self.started:
            if now - self.last_ctrl > 0.6:
                self.last_ctrl = now
                self._tx(b"J", b"", True)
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

    def advance(self, local_bits_now):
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
        sess.next_ping = t_now + 1.0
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


def draw_hud(sess, world, screen, font, stalled):
    W, H = screen.get_size()
    try:
        idx = sess.pid or 0
        hum = world.humans[idx] if len(world.humans) > idx else None
        if hum is not None and hum.alive:
            x, y = int(hum.pos.x), int(hum.pos.y) - int(getattr(hum, "radius", 20)) - 34
            pygame.draw.polygon(screen, (255, 235, 90), [(x - 14, y - 16), (x + 14, y - 16), (x, y + 6)])
            pygame.draw.polygon(screen, (0, 0, 0), [(x - 14, y - 16), (x + 14, y - 16), (x, y + 6)], 2)
    except Exception:
        pass
    ping = "핑 --" if sess.rtt is None else "핑 %dms" % int(sess.rtt)
    pn = getattr(sess.tr, "path_name", None)
    if pn:
        ping += " · " + pn()
    who = "P%d%s" % ((sess.pid or 0) + 1, "(방장)" if sess.host else "")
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


def lobby(screen, font):
    """온라인 방 만들기/참가. 성공 시 started 된 Session, 취소 시 None."""
    big, mid, small = _fonts(font)
    W, H = screen.get_size()
    clk = pygame.time.Clock()
    state = "menu"          # menu | host | join
    code_in = ""
    sess = None
    msg = ""
    connecting_since = None
    btns_menu = [
        _Btn((W // 2 - 380, 330, 760, 130), "방 만들기 · 1대1", "host2"),
        _Btn((W // 2 - 380, 500, 760, 130), "방 참가하기 (코드 입력)", "join"),
        _Btn((W // 2 - 380, 700, 760, 100), "뒤로", "back"),
    ]
    pad = []
    kx0, ky0, kw, kh, gap = W // 2 - 270, 330, 160, 110, 10
    keys = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "⌫", "0", "참가"]
    for i, k in enumerate(keys):
        r, c = divmod(i, 3)
        pad.append(_Btn((kx0 + c * (kw + gap), ky0 + r * (kh + gap), kw, kh), k, k))
    back_btn = _Btn((40, 40, 220, 90), "← 뒤로", "back")

    def start_host(nplayers):
        nonlocal sess, msg, state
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
                sess = Session(tr, HOST_ID, code, n=nplayers, host=True)
                state = "host"
                return
        msg = "인터넷 연결을 확인해 주세요 (공개 릴레이에 접속 실패)"

    def screen_msg(t):
        screen.fill((10, 14, 28))
        m = mid.render(t, True, (200, 220, 255))
        screen.blit(m, (W // 2 - m.get_width() // 2, H // 2))
        pygame.display.flip()
        pygame.event.pump()

    def start_join():
        nonlocal sess, msg, state
        code = code_in
        host, port = BROKERS[broker_index_for_code(code)]
        my_id = "g%08x" % random.getrandbits(32)
        tr = MqttTransport(host, port, code, my_id)
        screen_msg("방에 접속 중… " + host)
        if tr.connect():
            sess = Session(tr, my_id, code, n=2, host=False)
            state = "joining"
            return
        msg = "접속 실패 — 인터넷을 확인해 주세요"

    while True:
        mpos = None
        key_in = None
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                if sess:
                    sess.close(False)
                return None
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                mpos = ev.pos
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    key_in = "back"
                elif ev.key == pygame.K_BACKSPACE:
                    key_in = "⌫"
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    key_in = "참가"
                elif pygame.K_0 <= ev.key <= pygame.K_9:
                    key_in = chr(ev.key)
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

        if key_in == "back":
            if state in ("host", "joining") and sess:
                sess.close(False)
                sess = None
            if state == "menu":
                return None
            state, msg, code_in = "menu", "", ""
        elif state == "menu":
            if key_in in ("host2", "host3"):
                msg = ""
                start_host(2 if key_in == "host2" else 3)
            elif key_in == "join":
                state, msg, code_in = "join", "", ""
        elif state == "join":
            if key_in == "⌫":
                code_in = code_in[:-1]
            elif key_in == "참가":
                if len(code_in) == 6:
                    start_join()
                else:
                    msg = "6자리 코드를 입력해 주세요"
            elif key_in and key_in.isdigit() and len(code_in) < 6:
                code_in += key_in
                msg = ""

        if state in ("host", "joining") and sess:
            if sess.lobby_tick():
                return sess
            if state == "joining" and connecting_since is None:
                connecting_since = time.time()
            if state == "joining" and time.time() - connecting_since > 15:
                msg = "방을 못 찾았어요. 코드를 다시 확인해 주세요"
                sess.close(False)
                sess, state, connecting_since = None, "join", None

        # ---- 그리기 ----
        screen.fill((10, 14, 28))
        title = big.render("온라인 대전", True, (255, 220, 120))
        screen.blit(title, (W // 2 - title.get_width() // 2, 120))
        _draw_btn(screen, small, back_btn, (50, 30, 40), (220, 120, 140))
        if state == "menu":
            for b in btns_menu[:2]:
                _draw_btn(screen, mid, b)
            _draw_btn(screen, small, btns_menu[2], (50, 30, 40), (220, 120, 140))
            sub = small.render("서버 없이 방코드만으로 연결 · 공개 릴레이 사용", True, (150, 170, 210))
            screen.blit(sub, (W // 2 - sub.get_width() // 2, 220))
        elif state == "host":
            c = big.render("방코드  " + sess.code, True, (255, 255, 255))
            screen.blit(c, (W // 2 - c.get_width() // 2, 380))
            got = len(sess.guests)
            s = mid.render("친구가 이 코드를 입력하면 시작돼요  (%d/%d명)" % (1 + got, sess.n), True, (180, 210, 255))
            screen.blit(s, (W // 2 - s.get_width() // 2, 520))
            dots = "." * (1 + int(time.time() * 2) % 3)
            s2 = mid.render("상대 기다리는 중" + dots, True, (255, 230, 150))
            screen.blit(s2, (W // 2 - s2.get_width() // 2, 620))
        elif state == "join":
            shown = (code_in + "·" * (6 - len(code_in)))
            c = big.render(" ".join(shown), True, (255, 255, 255))
            screen.blit(c, (W // 2 - c.get_width() // 2, 190))
            for b in pad:
                _draw_btn(screen, mid, b, (70, 110, 70) if b.key == "참가" else (40, 52, 96))
        elif state == "joining":
            s = mid.render("방 %s 에 들어가는 중…" % code_in, True, (255, 230, 150))
            screen.blit(s, (W // 2 - s.get_width() // 2, 440))
        if msg:
            m = small.render(msg, True, (255, 130, 130))
            screen.blit(m, (W // 2 - m.get_width() // 2, H - 110))
        pygame.display.flip()
        clk.tick(30)
