# -*- coding: utf-8 -*-
"""
유준스타즈 온라인 (방코드) — 게임 데이터는 폰끼리 직접연결(P2P)로만 주고받는 락스텝 넷코드.

원리
- 두 기기가 같은 시드로 같은 시뮬레이션을 60Hz 고정 틱으로 돌린다.
- 매 틱마다 서로의 '입력(7비트)'만 주고받는다. (캐릭터 위치 같은 상태는 안 보냄)
- 상대 입력이 도착해야 다음 틱으로 넘어간다 (락스텝).
- 방코드 6자리 = 공개 브로커의 토픽 이름. 브로커는 방 찾기·주소 교환에만 쓴다 (내 서버는 없다).
"""
import os
import sys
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
BUILD = 92                  # 새 빌드마다 올림: 빌드 번호가 다르면 같은 방에 못 들어간다 (구버전 차단)
HOST_ID = "h00000000"       # 모든 id 는 9글자 고정 (UDP 패킷 헤더/ S 메시지 목록에서 사용)
TICK_HZ = 60
KEEP_TICKS = 900           # 입력 기록 보관(15초): 지연이 커도 재전송이 항상 진짜 입력을 담도록
DT = 1.0 / TICK_HZ

# 입력 비트
B_UP, B_DOWN, B_LEFT, B_RIGHT, B_BLINK, B_Q, B_E = 1, 2, 4, 8, 16, 32, 64
B_SLIDE = 128
PEER_NEWER = 0             # 온라인에서 본 더 높은 빌드 (구버전 판정용)


def broker_index_for_code(code):
    d = int(code[0])
    return 0 if d <= 3 else (1 if d <= 6 else 2)


# ----------------------------------------------------------------------------
# 전송 계층: 모든 참가자가 자기 토픽(root/code/<id>)에 발행, root/code/+ 를 구독 (풀메시)
# ----------------------------------------------------------------------------
def probe_brokers(timeout=1.0):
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


# ----------------------------------------------------------------------------
# 직접연결(P2P) — 게임 데이터는 폰끼리 직접 주고받는다. 공개 브로커(MQTT)는 방 찾기·주소 교환(신호)에만 쓴다.
#   1) 같은 와이파이(내부 주소)      2) IPv6 (통신사 LTE/5G)
#   3) 공유기 포트 열기 (UPnP · NAT-PMP · PCP)
#   4) UDP 구멍 뚫기 (STUN 으로 공인 주소 확인)
#   5) 통신사 대칭 NAT: 그쪽은 소켓 256개를 열고 상대는 포트를 훑어서 맞춘다 (생일 문제: 몇 초면 맞음)
#   6) 3명 이상에서 참가자끼리 안 뚫리면 방장 폰이 넘겨준다 (서버 릴레이 아님)
# ----------------------------------------------------------------------------
STUN_SERVERS = [("stun.l.google.com", 19302), ("stun.cloudflare.com", 3478), ("stun1.l.google.com", 19302),
                ("stun.nextcloud.com", 3478), ("stun2.l.google.com", 19302), ("stun.sipgate.net", 3478)]
STUN_IPS = [("74.125.250.129", 19302), ("162.159.207.0", 3478)]      # DNS 가 안 될 때
FAN_N = 256                 # 대칭 NAT 쪽이 여는 소켓 수
PATH_DEAD = 2.0             # 왕복 확인이 이만큼 없으면 죽은 길


def _ip4_private(ip):
    try:
        a, b = [int(x) for x in str(ip).split(".")[:2]]
    except Exception:
        return False
    return a == 10 or a == 127 or (a == 192 and b == 168) or (a == 172 and 16 <= b <= 31) or (a == 100 and 64 <= b <= 127) or (a == 169 and b == 254)


def _android_net():
    """(안드로이드, 메인 스레드에서만) 기본 네트워크 종류·공유기 주소. 다른 환경에선 빈 값."""
    r = {"net": "", "gw": []}
    if "ANDROID_ARGUMENT" not in os.environ:
        return r
    try:
        from jnius import autoclass, cast
        act = autoclass("org.kivy.android.PythonActivity").mActivity
        cm = cast("android.net.ConnectivityManager", act.getSystemService("connectivity"))
        nw = cm.getActiveNetwork()
        if nw is None:
            return r
        cap = cm.getNetworkCapabilities(nw)
        if cap is not None:
            r["net"] = "wifi" if cap.hasTransport(1) else ("cell" if cap.hasTransport(0) else "")
        lp = cm.getLinkProperties(nw)
        rt = lp.getRoutes()
        for i in range(rt.size()):
            x = rt.get(i)
            g = x.getGateway()
            if x.isDefaultRoute() and g is not None:
                h = g.getHostAddress()
                if h and ":" not in h and h != "0.0.0.0" and h not in r["gw"]:
                    r["gw"].append(h)
    except Exception:
        pass
    return r


_WIFI_LOCK = [None]


def _wifi_lock(on):
    """(안드로이드) 와이파이 절전 끄기: 절전 때문에 핑이 수십~수백ms 튀는 것 방지"""
    if "ANDROID_ARGUMENT" not in os.environ:
        return
    try:
        if on and _WIFI_LOCK[0] is None:
            from jnius import autoclass, cast
            act = autoclass("org.kivy.android.PythonActivity").mActivity
            wm = cast("android.net.wifi.WifiManager", act.getApplicationContext().getSystemService("wifi"))
            sdk = autoclass("android.os.Build$VERSION").SDK_INT
            lk = wm.createWifiLock(4 if sdk >= 29 else 3, "yjbs:p2p")      # 4 = 저지연, 3 = 고성능
            lk.setReferenceCounted(False)
            lk.acquire()
            _WIFI_LOCK[0] = lk
        elif not on and _WIFI_LOCK[0] is not None:
            _WIFI_LOCK[0].release()
            _WIFI_LOCK[0] = None
    except Exception:
        pass


# ---------------- 공유기 포트 열기 ----------------
def _gw_guess(ip):
    b = str(ip).rsplit(".", 1)[0]
    return [b + ".1", b + ".254"]


def _ssdp(lip, gws, wait=1.6):
    """UPnP 공유기 찾기 → 설명서 주소(LOCATION) 목록"""
    import socket
    out = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.bind((lip, 0))
        s.settimeout(0.2)
        try:
            s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
            s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(lip))
        except Exception:
            pass
    except Exception:
        return out
    sts = ("urn:schemas-upnp-org:device:InternetGatewayDevice:1", "urn:schemas-upnp-org:device:InternetGatewayDevice:2",
           "urn:schemas-upnp-org:service:WANIPConnection:1", "urn:schemas-upnp-org:service:WANPPPConnection:1")
    t0 = time.monotonic()
    n = 0
    while time.monotonic() - t0 < wait:
        if n < 3 and time.monotonic() - t0 >= n * 0.3:
            n += 1
            for st in sts:
                m = ("M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\nMX: 1\r\nST: %s\r\n\r\n" % st).encode()
                for d in ["239.255.255.250"] + list(gws):
                    try:
                        s.sendto(m, (d, 1900))
                    except Exception:
                        pass
        try:
            data, _a = s.recvfrom(4096)
        except Exception:
            if out and time.monotonic() - t0 > 0.5:
                break
            continue
        for ln in data.decode("latin-1").split("\r\n"):
            if ln.lower().startswith("location:"):
                u = ln.split(":", 1)[1].strip()
                if u not in out:
                    out.append(u)
    try:
        s.close()
    except Exception:
        pass
    return out


def _http_req(url, body=None, headers=None, timeout=2.0):
    import http.client
    import re
    m = re.match(r"http://([^/:]+)(?::(\d+))?(/.*)?$", url)
    if not m:
        return 0, ""
    c = http.client.HTTPConnection(m.group(1), int(m.group(2) or 80), timeout=timeout)
    try:
        c.request("POST" if body is not None else "GET", m.group(3) or "/", body, headers or {})
        r = c.getresponse()
        return r.status, r.read(200000).decode("utf-8", "replace")
    finally:
        c.close()


def _igd_find(lip, gws):
    """→ (제어 주소, 서비스 종류) 또는 None"""
    import re
    for loc in _ssdp(lip, gws):
        try:
            code, x = _http_req(loc)
            root = re.match(r"(http://[^/]+)", loc).group(1)
            mb = re.search(r"<URLBase>\s*(http://[^<\s]+)", x)
            if mb:
                root = re.match(r"(http://[^/]+)", mb.group(1)).group(1)
            for sv in re.findall(r"<service>(.*?)</service>", x, re.S):
                ty = re.search(r"<serviceType>\s*([^<\s]+)", sv)
                cu = re.search(r"<controlURL>\s*([^<\s]+)", sv)
                if ty and cu and ("WANIPConnection" in ty.group(1) or "WANPPPConnection" in ty.group(1)):
                    u = cu.group(1)
                    return (u if u.startswith("http://") else root + ("" if u.startswith("/") else "/") + u), ty.group(1)
        except Exception:
            continue
    return None


def _igd_call(igd, action, args=()):
    import re
    url, ty = igd
    b = ('<?xml version="1.0"?>\r\n<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
         '<s:Body><u:%s xmlns:u="%s">%s</u:%s></s:Body></s:Envelope>\r\n') % (action, ty, "".join("<%s>%s</%s>" % (k, v, k) for k, v in args), action)
    code, x = _http_req(url, b.encode(), {"Content-Type": 'text/xml; charset="utf-8"', "SOAPAction": '"%s#%s"' % (ty, action), "Connection": "close"})
    er = re.search(r"<errorCode>\s*(\d+)", x)
    return code == 200, x, int(er.group(1)) if er else 0


def _igd_map(igd, lip, lport, want):
    """공유기에 UDP 포트 열기 → (공인 IP, 포트) 또는 None"""
    import re
    ok, x, _e = _igd_call(igd, "GetExternalIPAddress")
    m = re.search(r"<NewExternalIPAddress>\s*([0-9.]+)", x)
    ext = m.group(1) if ok and m else None
    if not ext or ext == "0.0.0.0":
        return None
    for ep in [want] + [want + 1000 + i * 37 for i in range(4)]:
        for lease in (7200, 0):
            ok, x, er = _igd_call(igd, "AddPortMapping", (("NewRemoteHost", ""), ("NewExternalPort", ep), ("NewProtocol", "UDP"), ("NewInternalPort", lport),
                                  ("NewInternalClient", lip), ("NewEnabled", 1), ("NewPortMappingDescription", "yujunbs"), ("NewLeaseDuration", lease)))
            if ok:
                return ext, ep
            if er == 718:            # 이미 다른 기기가 쓰는 포트
                break
    return None


def _natpmp_map(gw, lip, lport, want):
    """NAT-PMP, 안 되면 PCP 로 UDP 포트 열기 → (공인 IP, 포트) 또는 None"""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.bind((lip, 0))
        s.settimeout(0.3)
        ext = mp = None
        nonce = os.urandom(12)
        pcp = (struct.pack(">BBHI", 2, 1, 0, 7200) + b"\0" * 10 + b"\xff\xff" + socket.inet_aton(lip)
               + nonce + struct.pack(">BBHHH", 17, 0, 0, lport, want) + b"\0" * 10 + b"\xff\xff" + b"\0" * 4)
        for _ in range(3):
            try:
                s.sendto(b"\0\0", (gw, 5351))
                s.sendto(struct.pack(">BBHHHI", 0, 1, 0, lport, want, 7200), (gw, 5351))
                s.sendto(pcp, (gw, 5351))
            except Exception:
                return None
            t0 = time.monotonic()
            while time.monotonic() - t0 < 0.4:
                try:
                    d, a = s.recvfrom(1200)
                except Exception:
                    break
                if a[0] != gw or len(d) < 8:
                    continue
                if d[0] == 0 and d[1] == 128 and len(d) >= 12 and d[2:4] == b"\0\0":
                    ext = ".".join(str(x) for x in d[8:12])
                elif d[0] == 0 and d[1] == 129 and len(d) >= 16 and d[2:4] == b"\0\0":
                    mp = struct.unpack(">H", d[10:12])[0]
                elif d[0] == 2 and d[1] == 129 and len(d) >= 60 and d[3] == 0 and d[24:36] == nonce:
                    return ".".join(str(x) for x in d[56:60]), struct.unpack(">H", d[42:44])[0]
                if ext and mp:
                    return ext, mp
        return None
    except Exception:
        return None
    finally:
        s.close()


class _Path:
    """상대에게 가는 길 하나 (내 소켓 + 상대 주소)"""
    __slots__ = ("sock", "addr", "v6", "rx", "ok", "rtt", "tc")

    def __init__(self, sock, addr, v6):
        self.sock, self.addr, self.v6 = sock, addr, v6
        self.rx = self.ok = self.tc = -99.0
        self.rtt = None


class _Peer:
    def __init__(self, sid, now):
        self.sid = sid
        self.cands = []            # [(ip, port, 종류)]  l=내부 6=IPv6 s=STUN 공인 m=공유기 포트
        self.nat = "?"             # cone / sym / x(UDP 막힘) / ?
        self.net = ""
        self.ips = []              # 공인 IP 들
        self.rng = None            # 대칭 NAT 가 쓰는 포트 범위 (좁을 때만)
        self.t_sig = self.t_rx = now
        self.t_try = None          # 연결 시도 시작
        self.t_conn = -99.0
        self.t_punch = -99.0
        self.paths = {}
        self.best = self.alt = None
        self.links = set()
        self.fan_i = self.fan_r = 0
        self.fan_t = -99.0
        self.sp_n, self.sp_last, self.sp_t0, self.sp_gen = 0, now, now, None


class MqttTransport:
    echoes = True      # 핑(P)은 네트워크 스레드에서 즉시 되돌려줌 -> 프레임이 느려도 핑이 안 부풀음

    def __init__(self, host, port, code, my_id):
        self.host, self.port, self.code, self.my_id = host, port, code, my_id
        self.q = queue.Queue()
        self.connected = threading.Event()
        self.client = None
        self.base = "%s/%s/" % (TOPIC_ROOT, code)
        self.t_out = self.base + my_id
        # ---- 직접연결 상태 ----
        self.p2p_on = False
        self.direct_only = False           # True(게임 중): 게임 데이터는 직접연결로만
        self._stop = False
        self.lk = threading.RLock()
        self.tok = struct.pack("<H", zlib.crc32(("yj2" + str(code)).encode()) & 0xFFFF)
        self.idb = my_id.encode()
        self.hd = b"Y" + self.tok + self.idb          # 데이터
        self.hc = b"y" + self.tok + self.idb          # 연결 확인(c/k)·연결 목록(L)
        self.usock = self.usock6 = None
        self.sel = None
        self.peers = {}                    # sid -> _Peer
        self.gone = {}
        self.members = None                # 게임 중: 참가자 id 목록 (그 외 사람은 무시)
        self.fan = []                      # 대칭 NAT 용 추가 소켓
        self.fan_t0 = 0.0
        self.unacked = {}                  # (sid, seq) -> [데이터, 다음 시각, 횟수, 시작, 신호서버로도 보냈나]
        self.rseq = random.getrandbits(15)
        self.rx_rel = {}                   # sid -> {"exp","seen","order","hold"}
        self.lip = None
        self.net, self.gw = "", []
        self.stun_ip = {}                  # 서버 이름 -> (ip, port)
        self.tids = {}
        self.stun = {}                     # 서버 ip -> (공인 ip, 포트, 시각)
        self.fan_map = []                  # 보조 소켓들의 (공인 ip, 포트)
        self.nat = "?"
        self.mapped = None                 # 공유기 포트 (공인 ip, 포트)
        self.igd = None
        self.t_start = time.monotonic()
        self.t_pub = self.t_stun = -99.0
        self._want_net = False
        self._dirty = True
        self.errs = []                     # 네트워크 스레드에서 난 오류 (진단용)
        self.rnd = random.Random(os.urandom(8))      # 네트워크 스레드 전용 난수. 전역 random 을 쓰면 시뮬레이션 난수열이 밀려서 두 폰의 게임이 어긋남

    def _err(self, where):
        if len(self.errs) < 30:
            import traceback
            self.errs.append(where + ": " + traceback.format_exc()[-400:])

    # ---------------- 신호(MQTT) ----------------
    def connect(self, timeout=7.0, patient=False):
        """1883 평문 → 실패하면 8883 TLS(통신사가 1883을 막는 경우 대비) 순서로 시도. 각 시도에서 재시도도 함."""
        # 방장(patient=False): 안 붙으면 바로 다음 서버로 넘어가도록 짧게. 참가자는 서버를 못 바꾸니 조금 더 끈질기게.
        plan = [(self.port, False, 3.0), (8883, True, 4.0), (self.port, False, 6.0)] if patient else [(self.port, False, 2.2), (8883, True, 2.6)]
        self._last_err = ""
        for port, tls, to in plan:
            self._use_port, self._use_tls = port, tls
            if self._connect_once(to):
                return True
        return False

    def _connect_once(self, timeout=7.0):
        self.connected.clear()
        self._stop = False
        try:
            import paho.mqtt.client as mqtt
        except Exception:
            return False
        cid = "yjbs-%s-%s" % (self.my_id, os.urandom(4).hex())
        try:
            c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid, protocol=mqtt.MQTTv311)
        except AttributeError:
            c = mqtt.Client(client_id=cid, protocol=mqtt.MQTTv311)

        def on_connect(client, userdata, flags, rc, *a):
            ok = (rc == 0) or (hasattr(rc, "is_failure") and not rc.is_failure)
            if ok:
                try:                                  # Nagle 끄기: 작은 패킷이 40~200ms 묶여 튀는 핑의 주범
                    import socket as _sk
                    client.socket().setsockopt(_sk.IPPROTO_TCP, _sk.TCP_NODELAY, 1)
                except Exception:
                    pass
                client.subscribe(self.base + "+", qos=1)
                self.connected.set()
                self._dirty = True

        def on_message(client, userdata, msg):
            sid = msg.topic.rsplit("/", 1)[-1]
            if sid == self.my_id or len(sid) != 9:
                return
            pl = bytes(msg.payload)
            try:
                if pl[:1] == b"U":
                    self._on_sig(sid, pl[1:])
                elif pl:
                    self._deliver(sid, pl, "m")
            except Exception:
                self._err("mqtt")

        c.on_connect = on_connect
        c.on_message = on_message
        c.reconnect_delay_set(1, 4)
        try:
            if getattr(self, "_use_tls", False):
                import ssl
                c.tls_set(cert_reqs=ssl.CERT_NONE)
                c.tls_insecure_set(True)
            c.connect_async(self.host, getattr(self, "_use_port", self.port), keepalive=8)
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

    def _pub(self, payload, qos=0):
        c = self.client
        if c is None:
            return
        try:
            c.publish(self.t_out, payload, qos=qos)
        except Exception:
            pass

    # ---------------- 소켓 열기 ----------------
    def _mk_sock(self, port=0, fam=4):
        import socket
        s = socket.socket(socket.AF_INET if fam == 4 else socket.AF_INET6, socket.SOCK_DGRAM)
        try:
            if fam == 6:
                try:
                    s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
                except Exception:
                    pass
            s.bind(("0.0.0.0" if fam == 4 else "::", port))
        except Exception:
            s.close()
            raise
        s.setblocking(False)
        return s

    def _open_main(self):
        """주 소켓(IPv4/IPv6). 포트는 내 내부주소로 정해서 공유기에 같은 포트가 계속 쌓이지 않게 한다."""
        import socket
        olds = [self.usock, self.usock6]
        s = None
        try:
            last = int(str(self.lip).split(".")[-1])
        except Exception:
            last = self.rnd.randrange(256)
        for k in range(6):
            try:
                s = self._mk_sock(41000 + last * 8 + k)
                break
            except Exception:
                s = None
        if s is None:
            s = self._mk_sock(0)
        s6 = None
        if os.environ.get("BS_NO_V6") != "1":
            try:
                s6 = self._mk_sock(0, 6)
            except Exception:
                s6 = None
        for x in (s, s6):
            if x is None:
                continue
            for lv, op, v in ((socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 20), (socket.SOL_SOCKET, socket.SO_SNDBUF, 1 << 20)):
                try:
                    x.setsockopt(lv, op, v)
                except Exception:
                    pass
            try:
                if x is s:
                    x.setsockopt(socket.IPPROTO_IP, socket.IP_TOS, 0xB8)      # 게임 패킷 우선순위
                else:
                    x.setsockopt(socket.IPPROTO_IPV6, 67, 0xB8)               # IPV6_TCLASS
            except Exception:
                pass
            self.sel.register(x, 1)
        self.usock, self.usock6 = s, s6
        for x in olds:
            self._drop_sock(x)

    def _drop_sock(self, x):
        if x is None:
            return
        try:
            self.sel.unregister(x)
        except Exception:
            pass
        try:
            x.close()
        except Exception:
            pass

    def start_p2p(self):
        import selectors
        if self.p2p_on:
            return
        try:
            self.sel = selectors.DefaultSelector()
            self.lip = self._local_ip()
            self._open_main()
        except Exception:
            return
        a = _android_net()                 # 자바 호출은 메인 스레드에서만
        self.net, self.gw = a["net"], a["gw"]
        _wifi_lock(True)
        self.p2p_on = True
        self.t_start = time.monotonic()
        try:
            sys.setswitchinterval(0.0005)
        except Exception:
            pass
        for f in (self._rx_loop, self._gather_loop, self._drive_loop):
            threading.Thread(target=f, daemon=True).start()
        threading.Thread(target=self._map_job, args=(self.lip,), daemon=True).start()

    def _local_ip(self):
        import socket
        for d in ("8.8.8.8", "192.168.0.1"):
            t = None
            try:
                t = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                t.connect((d, 80))
                ip = t.getsockname()[0]
                if ip and ip != "0.0.0.0" and not ip.startswith("127."):
                    return ip
            except Exception:
                pass
            finally:
                if t is not None:
                    t.close()
        return None

    def _local_ip6(self):
        import socket
        t = None
        try:
            t = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
            t.connect(("2001:4860:4860::8888", 80))
            ip = t.getsockname()[0].split("%")[0]
            if ip[:1] in ("2", "3") and ":" in ip:          # 전역 유니캐스트(2000::/3)만
                return ip
        except Exception:
            pass
        finally:
            if t is not None:
                t.close()
        return None

    # ---------------- 내 주소 모으기 ----------------
    def _resolve(self, srv):
        import socket
        try:
            self.stun_ip[srv] = (socket.gethostbyname(srv[0]), srv[1])
            self.t_stun = -99.0
        except Exception:
            pass

    def _stun_send(self, socks=None):
        srv = list(dict.fromkeys(self.stun_ip.values()))
        if not srv or (len(srv) < 2 and time.monotonic() - self.t_start > 2.5):
            srv += [x for x in STUN_IPS if x not in srv] if STUN_SERVERS and not STUN_SERVERS[0][0][:1].isdigit() else []
        now = time.monotonic()
        if len(self.tids) > 400:
            self.tids = {k: v for k, v in self.tids.items() if now - v[2] < 5.0}
        for i, sk in enumerate(socks if socks is not None else [self.usock]):
            for a in (srv if socks is None else srv[i % max(1, len(srv)):][:1]):
                tid = os.urandom(12)
                self.tids[tid] = (a[0], sk, now)
                try:
                    sk.sendto(struct.pack(">HHI", 0x0001, 0, 0x2112A442) + tid, a)
                except Exception:
                    pass

    def _on_stun(self, sk, d):
        t = self.tids.pop(d[8:20], None)
        if t is None:
            return
        i = 20
        got = None
        while i + 4 <= len(d):
            ty, ln = struct.unpack(">HH", d[i:i + 4])
            v = d[i + 4:i + 4 + ln]
            if ty == 0x0020 and ln >= 8 and v[1] == 1:
                got = (".".join(str(b ^ m) for b, m in zip(v[4:8], b"\x21\x12\xa4\x42")), struct.unpack(">H", v[2:4])[0] ^ 0x2112)
                break
            if ty == 0x0001 and ln >= 8 and v[1] == 1:
                got = (".".join(str(x) for x in v[4:8]), struct.unpack(">H", v[2:4])[0])
            i += 4 + ((ln + 3) & ~3)
        if got is None:
            return
        if sk is not self.usock:
            self.fan_map = (self.fan_map + [got])[-40:]
            self._dirty = True
            return
        self.stun[t[0]] = got + (time.monotonic(),)
        self._calc_nat()

    def _calc_nat(self):
        now = time.monotonic()
        v = sorted((x for x in self.stun.values() if now - x[2] < 45.0), key=lambda x: -x[2])
        old = (self.nat, self._srflx())
        if len(v) >= 2:
            # 같은 때에 물어본 답끼리만 비교 (주소가 바뀐 직후의 옛 답과 섞이지 않게)
            w = [x[:2] for x in v if v[0][2] - x[2] < 1.5]
            if len(w) >= 2:
                self.nat = "cone" if len(set(w)) == 1 else "sym"
        if old != (self.nat, self._srflx()):
            self._dirty = True

    def _srflx(self):
        v = sorted(self.stun.values(), key=lambda x: -x[2])
        return v[0][:2] if v else None

    def _my_info(self):
        c = []
        if self.lip and self.usock is not None:
            c.append([self.lip, self.usock.getsockname()[1], "l"])
        if self.usock6 is not None:
            ip6 = self._local_ip6()
            if ip6:
                c.append([ip6, self.usock6.getsockname()[1], "6"])
        if self.mapped:
            c.append([self.mapped[0], self.mapped[1], "m"])
        sx = self._srflx()
        if sx:
            c.append([sx[0], sx[1], "s"])
        smp = [x[:2] for x in self.stun.values()] + (self.fan_map[-16:] if self.nat == "sym" else [])
        ips = []
        for ip, _p in sorted(smp, key=lambda x: -sum(1 for y in smp if y[0] == x[0])):
            if ip not in ips:
                ips.append(ip)
        d = {"c": c, "n": self.nat, "i": ips[:4], "w": self.net}
        if self.nat == "sym" and len(smp) >= 5:
            ps = [p for _i, p in smp]
            if max(ps) - min(ps) < 6000:
                d["r"] = [min(ps), max(ps)]
        return d

    def _probe_ports(self):
        """대칭 NAT: 임시 소켓 몇 개로 통신사가 쓰는 공인 IP·포트 범위를 알아본다"""
        socks = []
        try:
            for _ in range(10):
                s = self._mk_sock(0)
                self.sel.register(s, 1)
                socks.append(s)
            self._stun_send(socks)
            time.sleep(1.0)
        except Exception:
            pass
        for s in socks:
            self._drop_sock(s)

    def _gather_loop(self):
        import json
        for srv in STUN_SERVERS:
            threading.Thread(target=self._resolve, args=(srv,), daemon=True).start()
        chg = 0
        probed = False
        t_ip = t_lk = 0.0
        while not self._stop:
            try:
                now = time.monotonic()
                if now - t_ip > 0.5:                       # 와이파이 ↔ 데이터 전환 감지
                    t_ip = now
                    ip = self._local_ip()
                    if ip and ip != self.lip:
                        chg += 1
                        if chg >= 2 or self.lip is None:
                            chg = 0
                            probed = False
                            self._net_changed(ip)
                    else:
                        chg = 0
                ps = list(self.peers.values())
                conn = bool(ps) and all(p.best is not None for p in ps)
                gap = 20.0 if conn else (8.0 if len(self.stun) >= 2 else 0.6)      # 계속 물어봐서 공유기의 임시 포트가 닫히지 않게
                if now - self.t_stun > gap:
                    self.t_stun = now
                    self._stun_send()
                if self.nat != "cone" and not self.stun and now - self.t_start > 6.0 and self.nat != "x":
                    self.nat = "x"                          # STUN 답이 하나도 없음 = UDP 막힌 망
                    self._dirty = True
                elif self.nat == "x" and self.stun:
                    self.nat = "?"
                if self.nat == "sym" and not probed:
                    probed = True
                    threading.Thread(target=self._probe_ports, daemon=True).start()
                gap = 3.0 if conn else (0.7 if ps else 2.0)
                if now - self.t_pub > gap or (self._dirty and now - self.t_pub > 0.1):
                    self.t_pub = now
                    self._dirty = False
                    self._pub(b"U" + json.dumps(self._my_info(), separators=(",", ":")).encode())
                if len(ps) > 1 and now - t_lk > 0.3:
                    t_lk = now
                    for p in ps:                            # 3명 이상: 내가 직접 닿는 사람 목록 공유
                        b = p.best
                        if b is not None:
                            self._raw(b.sock, self.hc + b"L" + b"".join(x.sid.encode() for x in ps if x.best is not None and x is not p), b.addr)
            except Exception:
                self._err("gather")
            time.sleep(0.05)

    def _net_changed(self, ip):
        with self.lk:
            self.lip = ip
            self.stun, self.fan_map, self.nat, self.mapped, self.igd = {}, [], "?", None, None
            try:
                self._open_main()
            except Exception:
                pass
            self._fan_close()
            for p in self.peers.values():
                p.paths, p.best, p.alt, p.t_try = {}, None, None, None
        self.t_stun = -99.0
        self.t_start = time.monotonic()
        self._want_net = True
        self._dirty = True
        for srv in STUN_SERVERS:
            threading.Thread(target=self._resolve, args=(srv,), daemon=True).start()
        threading.Thread(target=self._map_job, args=(ip,), daemon=True).start()
        try:                                                # 신호 서버도 옛 네트워크에 묶여 있으니 바로 다시 붙게
            import socket
            self.client.socket().shutdown(socket.SHUT_RDWR)
        except Exception:
            pass

    def _map_job(self, lip):
        try:
            self._map_run(lip)
        except Exception:
            self._err("map")

    def _map_run(self, lip):
        """공유기 포트 열기 (백그라운드). 되면 상대가 대칭 NAT 여도 한 번에 붙는다."""
        if not lip or not _ip4_private(lip) or os.environ.get("BS_NO_UPNP") == "1":
            return
        t_end = time.monotonic() + 1.0
        while not self.gw and "ANDROID_ARGUMENT" in os.environ and time.monotonic() < t_end:
            time.sleep(0.1)
        if self.net == "cell":                              # 데이터망엔 열 공유기가 없음
            return
        gws = list(dict.fromkeys(list(self.gw) + _gw_guess(lip)))
        port = self.usock.getsockname()[1]
        res = []

        def upnp():
            try:
                g = _igd_find(lip, gws)
                r = _igd_map(g, lip, port, port) if g else None
                if r and _ip4_private(r[0]):                # 공유기 안에 공유기: 바깥 공유기에도 열어 본다
                    g2 = _igd_find(lip, _gw_guess(r[0]))
                    r2 = _igd_map(g2, r[0], r[1], r[1]) if g2 and g2[0] != g[0] else None
                    r = r2 if r2 and not _ip4_private(r2[0]) else None
                if r:
                    self.igd = (g, r[1])
                    res.append(r)
            except Exception:
                pass

        def pmp(gw):
            r = _natpmp_map(gw, lip, port, port)
            if r and not _ip4_private(r[0]):
                res.append(r)
        th = [threading.Thread(target=upnp, daemon=True)] + [threading.Thread(target=pmp, args=(g,), daemon=True) for g in gws]
        for t in th:
            t.start()
        t0 = time.monotonic()
        while time.monotonic() - t0 < 12.0 and not res and any(t.is_alive() for t in th):
            time.sleep(0.05)
        if res and lip == self.lip and not self._stop:
            self.mapped = res[0]
            self._dirty = True

    # ---------------- 받기 ----------------
    def _on_sig(self, sid, body):
        import json
        if self._blocked(sid):
            return
        d = json.loads(body.decode())
        if not isinstance(d, dict):
            return
        now = time.monotonic()
        with self.lk:
            p = self.peers.get(sid)
            if p is None:
                p = self.peers[sid] = _Peer(sid, now)
                self._dirty = True
            p.t_sig = now
            c = [(str(x[0]), int(x[1]), str(x[2])) for x in d.get("c", []) if 0 < int(x[1]) < 65536][:10]
            if c != p.cands and p.best is None:
                p.t_punch = -99.0
            p.cands = c
            p.nat, p.net = str(d.get("n", "?")), str(d.get("w", ""))
            p.ips = [str(x) for x in d.get("i", [])][:4]
            r = d.get("r")
            if r and (p.rng is None or p.rng != tuple(r)):
                p.rng, p.sp_gen = tuple(int(x) for x in r), None

    def _rx_loop(self):
        while not self._stop:
            try:
                evs = self.sel.select(0.1)
            except Exception:
                time.sleep(0.005)
                continue
            if not evs and os.name == "nt":
                time.sleep(0.001)
            for key, _m in evs:
                sk = key.fileobj
                for _ in range(96):
                    try:
                        data, addr = sk.recvfrom(2048)
                    except (BlockingIOError, InterruptedError):
                        break
                    except ConnectionError:
                        continue
                    except Exception:
                        break
                    try:
                        self._on_dgram(sk, data, addr)
                    except Exception:
                        self._err("rx")

    def _on_dgram(self, sk, data, addr):
        m = data[:1]
        if m == b"Y" or m == b"y":
            if len(data) < 13 or data[1:3] != self.tok:
                return
            sid = data[3:12].decode(errors="ignore")
            if sid == self.my_id:
                return
            now = time.monotonic()
            p = self.peers.get(sid)
            if p is None:
                if self._blocked(sid):
                    return
                with self.lk:
                    p = self.peers.setdefault(sid, _Peer(sid, now))
            k = (sk, addr)
            x = p.paths.get(k)
            if x is None:
                if len(p.paths) > 24:
                    return
                x = p.paths[k] = _Path(sk, addr, sk is self.usock6)
            x.rx = p.t_rx = now
            if m == b"Y":
                self._deliver(sid, data[12:], "u")
                return
            ty = data[12:13]
            if ty == b"c":                                  # 연결 확인 → 그대로 답하고, 이 길을 나도 바로 확인
                self._raw(sk, self.hc + b"k" + data[13:21], addr)
                if now - x.tc > 0.2:
                    self._check(x, now)
            elif ty == b"k" and len(data) >= 21:
                r = now - struct.unpack("<d", data[13:21])[0]
                if 0.0 <= r < 5.0:
                    x.rtt = r if x.rtt is None or r < x.rtt * 0.5 else x.rtt * 0.75 + r * 0.25
                    x.ok = now
                    if p.best is None:
                        self._pick(p, now)
            elif ty == b"L":
                b = data[13:]
                p.links = set(b[i:i + 9].decode(errors="ignore") for i in range(0, len(b) - 8, 9))
        elif m == b"Z":                                     # 방장 폰이 넘겨주는 참가자끼리의 데이터
            if len(data) < 22 or data[1:3] != self.tok:
                return
            org, dst = data[3:12].decode(errors="ignore"), data[12:21].decode(errors="ignore")
            if dst == self.my_id:
                if org in self.peers:
                    self._deliver(org, data[21:], "z")
            elif self.my_id == HOST_ID:
                q = self.peers.get(dst)
                if q is not None and q.best is not None and org in self.peers:
                    self._raw(q.best.sock, data, q.best.addr)
        elif data[:2] == b"\x01\x01" and len(data) >= 20:
            self._on_stun(sk, data)

    def _deliver(self, sid, pl, via):
        k = pl[:1]
        if via == "m" and self.p2p_on and sid not in self.peers:
            if self._blocked(sid):
                return
            with self.lk:
                self.peers.setdefault(sid, _Peer(sid, time.monotonic()))
        if k == b"\x02":                                    # 확실 전송의 받음 확인
            if len(pl) >= 3:
                self.unacked.pop((sid, struct.unpack("<H", pl[1:3])[0]), None)
            return
        if k == b"\x01":
            if len(pl) < 4:
                return
            p = self.peers.get(sid)
            if p is not None:
                self._to_peer(p, b"\x02" + pl[1:3])
            for x in self._reorder(sid, struct.unpack("<H", pl[1:3])[0], pl[3:]):
                self._deliver(sid, x, "r")
            return
        if k == b"P":
            p = self.peers.get(sid)
            if via == "m":
                if p is None or p.best is None:
                    self._pub(b"O" + pl[1:])
            elif p is not None:
                self._to_peer(p, b"O" + pl[1:])
            return
        if k == b"O":
            pl = pl[:9] + struct.pack("<d", time.time())    # 도착 시각을 여기서 적음 → 프레임 대기 시간이 핑에 안 섞임
        self.q.put((sid, pl))

    def _reorder(self, sid, seq, pl):
        """확실 전송: 중복 제거 + 보낸 순서대로 (빠진 게 있으면 최대 0.35초 기다림)"""
        with self.lk:
            r = self.rx_rel.setdefault(sid, {"exp": None, "seen": set(), "order": [], "hold": {}})
            if seq in r["seen"]:
                return []
            r["seen"].add(seq)
            r["order"].append(seq)
            if len(r["order"]) > 4000:
                for x in r["order"][:1000]:
                    r["seen"].discard(x)
                del r["order"][:1000]
            if r["exp"] is None or seq == r["exp"]:
                out = [pl]
                r["exp"] = (seq + 1) & 0xFFFF
                while r["exp"] in r["hold"]:
                    out.append(r["hold"].pop(r["exp"])[1])
                    r["exp"] = (r["exp"] + 1) & 0xFFFF
                return out
            if ((seq - r["exp"]) & 0xFFFF) < 2000:
                r["hold"][seq] = (time.monotonic(), pl)
                return []
            return [pl]

    def _flush_hold(self, now):
        for sid, r in list(self.rx_rel.items()):
            if not r["hold"]:
                continue
            out = []
            with self.lk:
                if r["hold"] and now - min(v[0] for v in r["hold"].values()) > 0.35:
                    e = r["exp"]
                    s0 = min(r["hold"], key=lambda s: (s - e) & 0xFFFF)
                    r["exp"] = s0
                    while r["exp"] in r["hold"]:
                        out.append(r["hold"].pop(r["exp"])[1])
                        r["exp"] = (r["exp"] + 1) & 0xFFFF
            for x in out:
                self._deliver(sid, x, "r")

    # ---------------- 보내기 ----------------
    @staticmethod
    def _raw(sk, data, addr):
        try:
            sk.sendto(data, addr)
            return True
        except Exception:
            return False

    def _check(self, x, now):
        x.tc = now
        self._raw(x.sock, self.hc + b"c" + struct.pack("<d", now), x.addr)

    def _via_host(self, p):
        if self.my_id == HOST_ID or p.sid == HOST_ID:
            return None
        h = self.peers.get(HOST_ID)
        return h if h is not None and h.best is not None and p.sid in h.links else None

    def _to_peer(self, p, payload, dup=False):
        b = p.best
        if b is not None:
            pk = self.hd + payload
            ok = self._raw(b.sock, pk, b.addr)
            if dup:                                          # 다른 길이 있으면 그 길로, 없으면 같은 길로 한 번 더 (유실 대비)
                a = p.alt or b
                ok = self._raw(a.sock, pk, a.addr) or ok
            return ok
        h = self._via_host(p)
        if h is not None:
            pk = b"Z" + self.tok + self.idb + p.sid.encode() + payload
            if dup:
                self._raw(h.best.sock, pk, h.best.addr)
            return self._raw(h.best.sock, pk, h.best.addr)
        return False

    def send(self, payload, reliable=False):
        ps = list(self.peers.values()) if self.p2p_on else []
        if reliable:
            with self.lk:
                self.rseq = (self.rseq + 1) & 0xFFFF
                seq = self.rseq
            payload = b"\x01" + struct.pack("<H", seq) + payload
        miss = not ps
        now = time.monotonic()
        for p in ps:
            if reliable:
                self.unacked[(p.sid, seq)] = [payload, now + max(0.05, 1.5 * self._rtt(p) + 0.02), 0, now, False]
            if not self._to_peer(p, payload, not reliable):
                miss = True
        if miss and (reliable or not self.direct_only):      # 신호 서버는 연결 전·대기실, 그리고 꼭 가야 하는 알림(밴픽·나가기)의 비상용만
            self._pub(payload, 1 if reliable else 0)
            for p in ps:
                u = self.unacked.get((p.sid, seq)) if reliable else None
                if u is not None:
                    u[4] = True

    @staticmethod
    def _rtt(p):
        return p.best.rtt if p.best is not None and p.best.rtt is not None else 0.12

    def _arq(self, now):
        for k, u in list(self.unacked.items()):
            if now < u[1]:
                continue
            p = self.peers.get(k[0])
            if p is None or now - u[3] > 10.0:
                self.unacked.pop(k, None)
                continue
            u[2] += 1
            self._to_peer(p, u[0])
            u[1] = now + max(0.05, 1.5 * self._rtt(p) + 0.02) * min(6.0, 1.25 ** u[2])
            if u[2] >= 5 and not u[4]:
                u[4] = True
                self._pub(u[0], 1)

    # ---------------- 연결 뚫기·유지 ----------------
    def _pick(self, p, now):
        live = [x for x in list(p.paths.values()) if now - x.ok < PATH_DEAD and now - x.rx < 1.2 and x.rtt is not None]
        if not live:
            if p.best is not None:
                p.best = p.alt = None
                p.t_try = None
            return
        live.sort(key=lambda x: x.rtt)
        cur, top = p.best, live[0]
        if cur not in live or (top is not cur and (now - cur.rx > 0.35 or (top.rtt < cur.rtt * 0.8 and cur.rtt - top.rtt > 0.003))):
            if cur is None:
                p.t_conn = now
            p.best = cur = top
        p.alt = next((x for x in live if x is not cur and x.rtt < cur.rtt + 0.03), None)

    def _drive_peer(self, p, now):
        self._pick(p, now)
        n = 0
        for k, x in list(p.paths.items()):
            if now - x.rx < 3.0:
                if now - x.tc > 0.25 and n < 6:             # 살아 있는 길: 핑 재기 + 공유기 포트 유지
                    n += 1
                    self._check(x, now)
            elif now - x.rx > 12.0 and x is not p.best:
                p.paths.pop(k, None)
        if p.best is not None:
            p.t_try = None
            if now - p.t_punch > (0.25 if now - p.t_conn < 4.0 else 2.0):      # 더 빠른 길이 있는지 계속 찾아봄
                p.t_punch = now
                self._punch(p, now)
            return False
        if not p.cands:
            return True
        if p.t_try is None:
            p.t_try = now
            p.sp_n, p.sp_gen, p.sp_last, p.sp_t0, p.fan_i = 0, None, now, now, 0
        el = now - p.t_try
        if self.direct_only and self._via_host(p) is not None:
            if now - p.t_punch > 1.0:
                p.t_punch = now
                self._punch(p, now)
            return False
        if now - p.t_punch >= (0.04 if el < 8.0 else 0.1):
            p.t_punch = now
            self._punch(p, now, el < 0.3)
        if el > 0.5:
            self._birthday(p, now, el)
        return True

    @staticmethod
    def _raw_low(sk, data, addr, ttl=4):
        """멀리 못 가는 패킷: 내 공유기 문만 열고 상대 공유기엔 닿지 않게 (먼저 닿으면 포트가 바뀌어 버리는 공유기가 있음)"""
        import socket
        try:
            sk.sendmsg([data], [(socket.IPPROTO_IP, socket.IP_TTL, struct.pack("i", ttl))], 0, addr)
        except Exception:
            try:
                sk.sendto(data, addr)
            except Exception:
                pass

    def _punch(self, p, now, low=False):
        pk = self.hc + b"c" + struct.pack("<d", now)
        for ip, port, k in p.cands:
            if ":" in ip:
                if self.usock6 is not None:
                    self._raw(self.usock6, pk, (ip, port))
            elif low and k == "s":
                self._raw_low(self.usock, pk, (ip, port))
            else:
                self._raw(self.usock, pk, (ip, port))

    def _birthday(self, p, now, el):
        """통신사 대칭 NAT 뚫기: 대칭 쪽은 소켓 256개로 상대 주소를 두드려 포트 256개를 열어 두고, 상대는 그 IP 의 포트를 훑는다."""
        late = 3.0 if self.nat == "cone" and p.nat == "cone" else 4.0     # 일반 공유기끼리도 이만큼 안 되면 같은 방법으로 뚫는다
        sym_me = self.nat == "sym" or el > late
        sym_him = p.nat == "sym" or el > late
        if self.nat == "sym" and p.nat == "sym" and p.rng is None:       # 둘 다 대칭 + 포트가 전 범위로 흩어짐: 맞출 방법 없음
            return
        if sym_me:
            self._fan_open(now)
            tgt = [(c[0], c[1]) for c in p.cands if c[2] == "s"][:1]
            if tgt and not (sym_him and p.nat == "sym"):
                if p.fan_i >= len(self.fan) and now - p.fan_t > (1.2 if p.fan_r == 0 else 2.0):
                    p.fan_i = 0
                    p.fan_r += 1
                if p.fan_i == 0:
                    p.fan_t = now
                pk = self.hc + b"c" + struct.pack("<d", now)
                for sk in self.fan[p.fan_i:p.fan_i + 12]:
                    if p.fan_r == 0:                          # 첫 바퀴는 내 쪽 문만 열고, 그다음부터는 끝까지 보냄 (통신사 장비가 멀리 있는 경우)
                        self._raw_low(sk, pk, tgt[0], 5)
                    else:
                        self._raw(sk, pk, tgt[0])
                p.fan_i += 12
        if not sym_him or not p.ips:
            return
        if p.sp_n >= 2800:                                    # 한 바퀴 훑었으면 잠깐 쉬고 다시 (공유기 연결 표가 꽉 차지 않게)
            if now - p.sp_t0 < 14.0:
                p.sp_last = now
                return
            p.sp_n, p.sp_t0, p.sp_gen = 0, now, None
        k = min(8, int((now - p.sp_last) * (500.0 if p.sp_n < 900 else 320.0)))
        if k <= 0:
            return
        p.sp_last = now
        if p.sp_gen is None:
            p.sp_gen = self._ports(p.rng)
        pk = self.hc + b"c" + struct.pack("<d", now)
        fan = self.fan if self.nat == "sym" and self.fan else None         # 내 포트가 고정이면 주 소켓으로 훑어야 상대 공유기가 받아 줌
        for _ in range(k):
            p.sp_n += 1
            self._raw(self.rnd.choice(fan) if fan else self.usock, pk, (p.ips[p.sp_n % len(p.ips)], next(p.sp_gen)))

    def _ports(self, rng):
        """훑을 포트 순서: 통신사가 쓰는 범위(좁으면)를 먼저, 나머지는 전체에서 무작위"""
        near = []
        if rng:
            near = [x for x in range(max(1024, rng[0] - 300), min(65535, rng[1] + 500) + 1)]
            self.rnd.shuffle(near)
        i = 0
        while True:
            i += 1
            if near and i % 5:
                yield near.pop()
                if not near:
                    near = [x for x in range(max(1024, rng[0] - 300), min(65535, rng[1] + 500) + 1)]
                    self.rnd.shuffle(near)
            else:
                yield self.rnd.randrange(1024, 65536)

    def _fan_open(self, now):
        if self.fan:
            return
        with self.lk:
            out = []
            try:
                for _ in range(FAN_N):
                    s = self._mk_sock(0)
                    self.sel.register(s, 1)
                    out.append(s)
            except Exception:
                pass
            self.fan = out
            self.fan_t0 = now
            for p in self.peers.values():
                p.fan_i = p.fan_r = 0

    def _fan_close(self, keep=()):
        fan, self.fan = self.fan, [s for s in self.fan if s in keep]
        for s in fan:
            if s not in keep:
                self._drop_sock(s)

    def _fan_manage(self, now):
        if not self.fan:
            return
        ps = list(self.peers.values())
        used = {x.sock for p in ps for x in list(p.paths.values()) if now - x.rx < 4.0}
        if all(p.best is not None and now - p.t_conn > 1.5 for p in ps):
            if len(self.fan) > len(used & set(self.fan)):
                self._fan_close(used)                         # 다 붙었으면 쓰는 소켓만 남김
        elif now - self.fan_t0 > 16.0 and not any(s in used for s in self.fan):
            self._fan_close()                                 # 오래 안 맞으면 새 포트 묶음으로 다시

    def _drive_loop(self):
        while not self._stop:
            now = time.monotonic()
            busy = False
            for p in list(self.peers.values()):
                try:
                    if not self.direct_only and now - max(p.t_sig, p.t_rx) > 9.0:       # 대기실에서 사라진 사람은 지움
                        self.drop_peer(p.sid, False)
                        continue
                    busy = self._drive_peer(p, now) or busy
                except Exception:
                    self._err("drive")
            try:
                self._arq(now)
                self._flush_hold(now)
                self._fan_manage(now)
            except Exception:
                self._err("tick")
            time.sleep(0.008 if busy or self.unacked else 0.03)

    def _blocked(self, sid):
        return (self.members is not None and sid not in self.members) or (sid in self.gone and time.monotonic() - self.gone[sid] < 10.0)

    def set_members(self, sids):
        """게임 시작: 참가자만 남기고 정리 (나간 사람을 계속 기다리거나 두드리지 않게). None 이면 대기실로 되돌림"""
        self.members = None if sids is None else set(sids)
        if sids is not None:
            for x in [x for x in self.peers if x not in self.members]:
                self.drop_peer(x)

    def drop_peer(self, sid, block=True):
        """나간 사람 정리 (안 지우면 그 사람을 계속 기다리느라 '전원 직접연결'이 영영 안 됨)"""
        with self.lk:
            self.peers.pop(sid, None)
            self.rx_rel.pop(sid, None)
            for k in [k for k in self.unacked if k[0] == sid]:
                self.unacked.pop(k, None)
            if block:
                self.gone[sid] = time.monotonic()

    # ---------------- 상태 ----------------
    def _reach(self, p):
        return p.best is not None or self._via_host(p) is not None

    def p2p_pending(self):
        """상대가 있는데 아직 직접연결이 안 된 상태인가"""
        return self.p2p_on and not self.p2p_all_ready()

    def p2p_all_ready(self, sids=None):
        ps = [self.peers.get(s) for s in sids] if sids is not None else list(self.peers.values())
        return bool(ps) and all(p is not None and self._reach(p) for p in ps)

    def pair_rtt_ms(self):
        """(방장) 참가자끼리 직접 못 닿아 방장 폰을 거치는 쌍의 왕복 시간 중 최대 (없으면 0)"""
        if self.my_id != HOST_ID:
            return 0.0
        ps = [p for p in list(self.peers.values()) if p.best is not None and p.best.rtt is not None]
        m = 0.0
        for i, a in enumerate(ps):
            for b in ps[i + 1:]:
                if b.sid not in a.links or a.sid not in b.links:
                    m = max(m, (a.best.rtt + b.best.rtt) * 1000.0)
        return m

    def path_name(self):
        ps = list(self.peers.values())
        if not self.p2p_on:
            return "릴레이"
        if not ps or not all(self._reach(p) for p in ps):
            return "직접연결 잇는 중"
        if any(p.best is None for p in ps):
            return "직접(P2P·방장 경유)"
        return "직접(P2P·v6)" if all(p.best.v6 for p in ps) else "직접(P2P)"

    def p2p_status(self):
        """대기실 표시용: {"ok", "ms", "sec", "hint"}"""
        now = time.monotonic()
        ps = list(self.peers.values())
        bad = [p for p in ps if not self._reach(p)]
        ms = [p.best.rtt * 1000 for p in ps if p.best is not None and p.best.rtt is not None]
        r = {"ok": bool(ps) and not bad, "ms": int(max(ms)) if ms else None, "sec": 0, "hint": None}
        if bad:
            p = bad[0]
            r["sec"] = int(now - p.t_try) if p.t_try is not None else 0
            if r["sec"] >= 12:
                same = bool(self._srflx() and p.ips and self._srflx()[0] in p.ips)
                if self.nat == "x":
                    r["hint"] = "내 %s가 게임 연결을 막고 있어요 → %s로 바꿔 보세요" % (("데이터", "와이파이") if self.net == "cell" else ("와이파이", "데이터"))
                elif p.nat == "x":
                    r["hint"] = "상대 %s가 게임 연결을 막고 있어요 → 상대가 %s로 바꿔 보세요" % (("데이터", "와이파이") if p.net == "cell" else ("와이파이", "데이터"))
                elif same and self.nat != "sym":
                    r["hint"] = "같은 와이파이인데 공유기가 기기끼리 연결을 막아요 → 한 명만 데이터로 바꿔 보세요"
                elif self.nat == "sym" and p.nat == "sym":
                    r["hint"] = "둘 다 통신사 데이터라 막혔어요 → 한 명만 와이파이로 바꾸면 바로 돼요"
                else:
                    r["hint"] = "연결이 오래 걸려요 → 한 명이 와이파이·데이터를 바꿔 보세요"
        return r

    def poll(self):
        if self._want_net:                                    # 네트워크가 바뀌면 메인 스레드에서 다시 확인
            self._want_net = False
            a = _android_net()
            self.net, self.gw = a["net"], a["gw"]
            self._dirty = True
        out = []
        try:
            while True:
                out.append(self.q.get_nowait())
        except queue.Empty:
            pass
        return out

    def close(self):
        if self.p2p_on:                                       # 아직 확인 안 된 알림(나가기 등)은 한 번 더 보내고 닫음
            for k, u in list(self.unacked.items()):
                p = self.peers.get(k[0])
                if p is not None and time.monotonic() - u[3] < 3.0:
                    self._to_peer(p, u[0], True)
        self._stop = True
        on, self.p2p_on = self.p2p_on, False
        ig, self.igd = self.igd, None
        if ig is not None:
            threading.Thread(target=self._unmap, args=ig, daemon=True).start()
        for s in [self.usock, self.usock6] + self.fan:
            self._drop_sock(s)
        self.usock = self.usock6 = None
        self.fan = []
        if on:
            _wifi_lock(False)
        c, self.client = self.client, None
        if c is not None:
            try:
                c.loop_stop()
                c.disconnect()
            except Exception:
                pass

    @staticmethod
    def _unmap(igd, port):
        try:
            _igd_call(igd, "DeletePortMapping", (("NewRemoteHost", ""), ("NewExternalPort", port), ("NewProtocol", "UDP")))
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
    return max(2, min(80, int(math.ceil((rtt_ms / 2.0 + 4.0) / (1000.0 / TICK_HZ)))))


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
        self.sim_rng = None
        self.rs_buf, self.rs_pending, self.rs_want = {}, None, []
        self.rs_last_req, self.rs_times, self.resyncs = 0.0, [], 0
        self._rs_bad_w, self._rs_bad_p = set(), set()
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
        self._pend_set = False
        self.intro_until = INTRO_FIRST
        self._last_round = None
        self.intro_t0 = None
        self.intro_total = INTRO_FIRST / 60.0
        self.opp_pid = None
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
        self.guest_p2p = {}        # sid -> 그 참가자가 나머지 전원과 직접연결됐나
        self.kicked = {}
        self.go = False
        self.last_m = 0.0
        self.m_dirty = True
        self.got_m = False
        self.m_rx = 0.0
        self.extra = []            # 픽/밴·로드아웃 등 부가 메시지 큐 (kind, body)
        self.epoch = 0             # 판(리겜)마다 +1 — 지난 판의 늦은 패킷을 버리기 위함
        self.rounds = 0
        self.rematch_ok = False
        self.dodged = False
        self.chat = []             # (pid, text, ts) — 대기실 채팅
        self.pins = []             # (pid, pin_id, ts) — 인게임 핀(감정표현)
        self.last_pin = 0.0
        self.pendD = None          # (적용 틱, 새 D)
        self.pendQ = []            # (참가자) 방장이 예약한 지연 변경들
        self.rtt_hist = {}         # sid -> 최근 핑 표본
        self.stall_marks = []
        self.peer_stat = {}        # sid -> (최근 6초 멈춤 수, 프레임 ms, 받은 시각)
        self.my_frame_ms = 16.7
        self.last_gstat = 0.0
        self.stall_frames = 0
        self.stall_time = 0.0
        self.last_dchg = 0.0
        self.last_adapt = 0.0

    def my_pid(self):
        return 0 if self.host else (self.pid if self.pid is not None else 1)

    PIN_CD = 2.5      # 핀 쿨타임(초)
    CHAT_CD = 0.8     # 채팅 쿨타임(초)

    def _next_seq(self):
        self.tx_seq = (getattr(self, "tx_seq", 0) + 1) & 0xFFFF
        return struct.pack("<H", self.tx_seq)

    def _fresh(self, sid, body):
        """같은 메시지가 P2P와 릴레이로 두 번 오면 한 번만 받는다. 반환: 번호 뗀 본문 or None"""
        if len(body) < 2:
            return None
        seq = struct.unpack("<H", body[:2])[0]
        seen = self.__dict__.setdefault("rx_seen", {}).setdefault(sid, [])
        if seq in seen:
            return None
        seen.append(seq)
        if len(seen) > 64:
            del seen[0]
        return body[2:]

    def chat_cooldown(self):
        return max(0.0, self.CHAT_CD - (time.time() - getattr(self, "last_chat", 0.0)))

    def pin_cooldown(self):
        return max(0.0, self.PIN_CD - (time.time() - self.last_pin))

    def send_chat(self, text):
        text = " ".join(text.split())[:60]
        if not text:
            return False
        now = time.time()
        if now - getattr(self, "last_chat", 0.0) < self.CHAT_CD:
            return False
        self.last_chat = now
        self.chat.append((self.my_pid(), text, now))
        self.chat = self.chat[-40:]
        pl = self._next_seq() + text.encode("utf-8")
        self._tx(b"T", pl, True)
        # 한 번 더(0.4초 뒤) 보내서 유실 대비 — 받는 쪽이 번호로 중복 제거
        self.__dict__.setdefault("resend", []).append((now + 0.4, b"T", pl))
        return True

    def send_pin(self, i):
        now = time.time()
        if now - self.last_pin < self.PIN_CD or not (0 <= i < len(PINS)):
            return False
        self.last_pin = now
        self.pins.append((self.my_pid(), i, now))
        self.pins = self.pins[-12:]
        pl = self._next_seq() + bytes([i])
        self._tx(b"E", pl, True)
        self.__dict__.setdefault("resend", []).append((now + 0.4, b"E", pl))
        return True

    def flush_resend(self):
        rs = self.__dict__.get("resend")
        if not rs:
            return
        now = time.time()
        keep = []
        for t, k, pl in rs:
            if now >= t:
                self._tx(k, pl, True)
            else:
                keep.append((t, k, pl))
        self.resend = keep

    def kick_guest(self):
        """(방장) 참가자 추방"""
        self._tx(b"X", b"", True)
        for g in list(self.guests):
            self.kicked[g] = time.time()
            _t = threading.Timer(1.0, getattr(self.tr, "drop_peer", lambda *_a: None), args=(g,))
            _t.daemon = True
            _t.start()
            self.guests.remove(g)
            self.guest_ready.pop(g, None)
            self.guest_seen.pop(g, None)
            self.guest_p2p.pop(g, None)
        self.ids = {HOST_ID: 0}
        self.host_ready = False
        self.ver += 1
        self.m_dirty = True

    def reset_for_rematch(self):
        """판이 끝난 뒤 같은 방(대기실)으로 돌아간다. 연결은 그대로 유지."""
        now = time.time()
        self.rounds += 1
        self.started = False
        self.tr.direct_only = False
        getattr(self.tr, "set_members", lambda *_a: None)(None)
        self.guest_p2p = {}
        self.go = False
        self.tick = 0
        self.local, self.remote = {}, {}
        self.cheat_sched, self.cheat_state, self.cheat_sent = {}, {}, 0
        self.sent_upto = -1
        self.hashes, self.peer_hashes = {}, {}
        self.desync_at = None
        self.sim_rng = None
        self.rs_buf, self.rs_pending, self.rs_want = {}, None, []
        self.snap_hist, self.host_snaps = {}, {}
        self.peer_stat = {}
        self.stall_frames, self.stall_time = 0, 0.0
        self._cmp_done = set()
        self._bad = 0
        self.closed_reason = None
        self.acc, self.last_t, self.stall_since = 0.0, None, None
        self.over_ticks = 0
        self.dodged = False
        self._pend_set = False
        self.intro_until = INTRO_FIRST
        self._last_round = None
        self.intro_t0 = None
        self.intro_total = INTRO_FIRST / 60.0
        self.opp_pid = None
        self.acked = set()
        self.measure_t0 = None
        self.wait_t0 = None
        self.ready = False
        self.pendD, self.pendQ = None, []
        self.stall_marks = []
        self.rtt_samples = {}
        self.extra = []
        self.my_ready = False
        self.host_ready = False
        self.guest_ready = {}
        self.last_rx = now
        self.m_rx = now
        self.m_dirty = True
        self.epoch = (self.epoch + 1) & 255
        self.pins = []
        if self.host:
            self.seed = random.SystemRandom().getrandbits(32)
            self.ver += 1
            for g in self.guests:
                self.guest_seen[g] = now
        else:
            self.ids = {}
            self.pid = None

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

    def send_inputs(self, k, window=24):
        n = min(window, k + 1)
        bits = bytes(self.local.get(k - n + 1 + i, 0) for i in range(n))
        self._tx(b"I", bytes([self.epoch & 255]) + struct.pack("<IB", k, n) + bits)

    # ---- 수신 ----
    def pump(self):
        self.flush_resend()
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
            if time.time() - self.kicked.get(sid, -99.0) < 10.0:
                return
            if sid not in self.guests and not self.started and len(self.guests) < self.n - 1:
                self.guests.append(sid)
                self.ids[sid] = len(self.guests)
                self.m_dirty = True
            if sid in self.guests:
                self.guest_seen[sid] = time.time()
                if len(body) >= 2:
                    self.guest_ready[sid] = bool(body[0]) and body[1] == (self.ver & 255)
                if len(body) >= 3:
                    self.guest_p2p[sid] = bool(body[2])
        elif kind == b"M" and not self.host and not self.started:
            if len(body) >= 4:
                comp, ver, hr, ng = body[0] & 15, body[1], body[2], body[3]
                if body[0] >> 4 >= 2:
                    self.n = body[0] >> 4
                self.n_guests = ng
                if ver != self.ver or comp != self.comp:
                    self.my_ready = False
                self.comp, self.ver, self.host_ready = comp, ver, bool(hr)
                self.title = body[4:].decode("utf-8", "ignore")[:24]
                self.got_m = True
                self.m_rx = time.time()
        elif kind == b"T":
            who = 0 if sid == HOST_ID else self.ids.get(sid, 1)
            body = self._fresh(sid, body)
            txt = body.decode("utf-8", "ignore")[:60] if body is not None else ""
            if txt:
                self.chat.append((who, txt, time.time()))
                self.chat = self.chat[-40:]
        elif kind == b"V" and len(body) >= 2:
            theirs = struct.unpack("<H", body[:2])[0]
            self.__dict__.setdefault("peer_build", {})[sid] = theirs
            if theirs > BUILD:
                global PEER_NEWER
                PEER_NEWER = max(PEER_NEWER, theirs)
            if theirs != BUILD and self.closed_reason is None and not self.started:
                self.closed_reason = "버전이 달라요 (내 v%d / 상대 v%d) — %s 쪽을 최신 버전으로 업데이트하세요" % (
                    BUILD, theirs, "내" if theirs > BUILD else "상대")
        elif kind == b"R" and len(body) >= 2:
            self.opp_rating = struct.unpack("<H", body[:2])[0]
            if len(body) >= 4:
                self.opp_pid = struct.unpack("<H", body[2:4])[0]
        elif kind == b"E" and body:
            who = 0 if sid == HOST_ID else self.ids.get(sid, 1)
            body = self._fresh(sid, body)
            nowp = time.time()
            lastp = self.__dict__.setdefault("rx_pin_t", {})
            if body and nowp - lastp.get(sid, 0.0) < 1.2:      # 도배 방지: 상대가 쿨타임을 무시해도 받는 쪽에서 막음
                body = None
            if body:
                lastp[sid] = nowp
            if body and body[0] < len(PINS):
                self.pins.append((who, body[0], time.time()))
                self.pins = self.pins[-12:]
        elif kind in (b"B", b"L", b"K", b"b"):
            self.extra.append((kind, body))
        elif kind == b"S" and not self.host and not self.started:
            seed, d, n = struct.unpack("<IBB", body[:6])
            lst = [body[6 + 9 * i: 15 + 9 * i].decode() for i in range(n - 1)]
            if self.my_id not in lst:
                return                       # 방이 꽉 참 / 내 자리 없음
            if len(body) > 6 + 9 * (n - 1):
                self.comp = body[6 + 9 * (n - 1)]
            if len(body) > 7 + 9 * (n - 1):
                self.epoch = body[7 + 9 * (n - 1)]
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
            if p is None or not body or body[0] != (self.epoch & 255):
                return
            body = body[1:]
            k, n = struct.unpack("<IB", body[:5])
            arr = body[5:5 + n]
            rem = self.remote.setdefault(p, {})
            for i, b in enumerate(arr):
                t = k - n + 1 + i
                if t >= 0 and t not in rem:
                    rem[t] = b
        elif kind == b"Z" and not self.host:
            if len(body) >= 6 and body[0] == (self.epoch & 255):
                T, n = struct.unpack("<IB", body[1:6])
                recs = []
                for i in range(n):
                    o = 6 + i * 49
                    if o + 49 > len(body):
                        recs = None
                        break
                    x, y, h, vx, vy, _z, a = struct.unpack("<ddddddB", body[o:o + 49])
                    recs.append((x, y, h, bool(a), vx, vy))
                if recs is not None:
                    self.__dict__.setdefault("host_snaps", {})[T] = recs
        elif kind == b"X" and len(body) >= 7 and body[0] == (self.epoch & 255):
            T, pid, fl = struct.unpack("<IBB", body[1:7])
            if pid == self.ids.get(sid):                      # 자기 치트만 켤 수 있음
                self.__dict__.setdefault("cheat_sched", {})[T] = self.__dict__.get("cheat_sched", {}).get(T, []) + [(pid, fl)]
        elif kind == b"C":
            p = self.ids.get(sid)
            if p is None or not body or body[0] != (self.epoch & 255):
                return
            t, h = struct.unpack("<II", body[1:9])
            self.peer_hashes.setdefault(p, {})[t] = h
            self._cmp_hash(t)
        elif kind == b"P":
            self._tx(b"O", body)             # (MQTT 는 전송 계층이 즉시 처리)
        elif kind == b"O":
            (t0,) = struct.unpack("<d", body[:8])
            t1 = struct.unpack("<d", body[8:16])[0] if len(body) >= 16 else time.time()     # 전송 계층이 적어 준 도착 시각
            r = max(0.1, (t1 - t0) * 1000.0)
            old = self.rtts.get(sid)
            self.rtts[sid] = r if old is None else old * 0.8 + r * 0.2
            self.rtt_samples.setdefault(sid, []).append(r)
            h = self.rtt_hist.setdefault(sid, [])
            h.append(r)
            if len(h) >= 4 and r < 0.4 * sorted(h[-6:])[len(h[-6:]) // 2] and r < 60:
                del h[:-2]                     # 경로가 릴레이→P2P로 바뀌어 핑이 확 줄면 옛 표본 버림
            if len(h) > 48:
                del h[0]
        elif kind == b"G":
            if len(body) >= 4 and body[0] == (self.epoch & 255):
                self.peer_stat[sid] = (body[1], float(body[2]), time.time(), body[3])
        elif kind == b"H" and self.started:
            self.dodged = True               # 상대가 ESC로 닷지 → 내 승리, 같이 방으로
        elif kind == b"X" and not self.host:
            self.closed_reason = "방장이 추방했어요"
        elif kind == b"D" and not self.host:
            t, nd = struct.unpack("<IB", body[:5])
            if t > self.tick and all(t != x[0] for x in self.pendQ):      # 앞선 변경이 아직 적용 전이어도 잃지 않게 줄 세움 (덮어쓰면 그 틱의 입력이 서로 달라져 어긋남)
                self.pendQ.append((t, nd))
                self.pendQ.sort()
        elif kind == b"W" and self.host:
            if sid in self.ids and sid not in self.rs_want:
                self.rs_want.append(sid)
        elif kind == b"F" and not self.host and len(body) >= 10 and body[0] == (self.epoch & 255) and body[1] == (self.pid & 255):
            T, idx, tot = struct.unpack("<IHH", body[2:10])
            buf = self.rs_buf.setdefault(T, {})
            buf[idx] = body[10:]
            if len(buf) >= tot and all(i in buf for i in range(tot)):
                self.rs_pending = (T, b"".join(buf[i] for i in range(tot)))
                self.rs_buf = {}
        elif kind == b"Q":
            if self.host and not self.started:
                if sid in self.guests:       # 대기실에서 참가자가 나감
                    self.guests.remove(sid)
                    self.ids = {HOST_ID: 0}
                    for i, g in enumerate(self.guests):
                        self.ids[g] = i + 1
                    self.guest_ready.pop(sid, None)
                    self.guest_seen.pop(sid, None)
                    self.guest_p2p.pop(sid, None)
                    self.m_dirty = True
                getattr(self.tr, "drop_peer", lambda *_a: None)(sid)
            else:
                self.closed_reason = "방장이 방을 닫았어요" if (not self.host and not self.started) else "상대가 방을 나갔어요"

    def _begin(self):
        if self.started:
            return
        self.started = True
        self.tr.direct_only = True            # 여기부터 게임 데이터는 직접연결로만 (릴레이 안 씀)
        getattr(self.tr, "set_members", lambda *_a: None)([i for i in (self.guests if self.host else self.ids) if i != self.my_id])
        self.last_dchg = time.time()          # 시작 직후엔 지연을 바로 줄이지 않음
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
        if not self.started and now - getattr(self, "last_v", 0.0) > 1.0:
            self.last_v = now
            self._tx(b"V", struct.pack("<H", BUILD))
            if self.n == 2:
                try:
                    import rating as _rt
                    self._tx(b"R", _rating_msg(_rt))
                except Exception:
                    pass
        if self.host and not self.started and self.guests and self.closed_reason is None:
            pb = self.__dict__.setdefault("peer_build", {})
            fs = self.__dict__.setdefault("guest_first", {})
            for g in list(self.guests):
                t0 = fs.setdefault(g, now)
                if g not in pb and now - t0 > 4.0:          # V 를 안 보내는 건 구버전 앱
                    self.kick_guest()
                    self.kick_note = "구버전 참가자를 내보냈어요 (최신 버전이 필요해요)"
                    fs.pop(g, None)
                    break
        if self.host and not self.started:
            # 대기실: 설정 방송 + 참가자 생존 확인
            for g in list(self.guests):
                if now - self.guest_seen.get(g, now) > 5.0:
                    self.guests.remove(g)
                    self.guest_ready.pop(g, None)
                    self.guest_seen.pop(g, None)
                    self.guest_p2p.pop(g, None)
                    getattr(self.tr, "drop_peer", lambda *_a: None)(g)
                    self.ids = {HOST_ID: 0}
                    for i, gg in enumerate(self.guests):
                        self.ids[gg] = i + 1
                    self.m_dirty = True
            if now - self.last_m > 1.0 or self.m_dirty:          # 직접연결을 기다리는 동안에도 계속 보냄 (안 보내면 참가자가 8초 뒤 나가 버림)
                self.last_m = now
                body = bytes([(self.comp & 15) | (self.n << 4), self.ver & 255, 1 if self.host_ready else 0, len(self.guests)]) + self.title.encode("utf-8")[:60]
                self._tx(b"M", body, self.m_dirty)
                self.m_dirty = False
            if not self.go and self.host_ready and len(self.guests) >= self.n - 1 and \
                    all(self.guest_ready.get(g) for g in self.guests):
                self.go = True
        if self.host and not self.started and self.go:
            if len(self.guests) >= self.n - 1:
                # 모두 입장: 직접연결이 전원 될 때까지 시작하지 않는다 (릴레이로 느리게 시작하는 일 없음)
                if self.wait_t0 is None:
                    self.wait_t0 = now
                if not self.p2p_ready():
                    self.measure_t0 = None
                    self.rtt_samples = {}
                    self.ready = False
                    return self.started
                # 핑을 재서 입력 지연(D)을 정한다
                if self.measure_t0 is None:
                    self.measure_t0 = now
                    self.next_ping = 0.0
                if not self.ready:
                    if now >= self.next_ping:
                        self.next_ping = now + 0.05
                        self._tx(b"P", struct.pack("<d", now))
                    enough = all(len(self.rtt_samples.get(g, [])) >= 10 for g in self.guests)
                    if enough or (now - self.measure_t0 > 2.5 and any(self.rtt_samples.get(g) for g in self.guests)) or now - self.measure_t0 > 6.0:
                        worst = 0.0
                        for g in self.guests:
                            sm = sorted(self.rtt_samples.get(g, [120.0]))
                            if sm:
                                _sl = sm[:max(3, int(len(sm) * 0.6))]          # 느린 길(릴레이) 답은 제외, 빠른 길 기준
                                _p9 = _sl[-1]
                                worst = max(worst, _p9 + 0.5 * max(0.0, _p9 - _sl[len(_sl) // 2]))
                            else:
                                worst = max(worst, 120.0)
                        worst = max(worst, getattr(self.tr, "pair_rtt_ms", lambda: 0.0)())
                        self.D = delay_for_rtt(worst) + 1          # 시작은 1틱 넉넉하게 → 첫 몇 초 끊김 방지 (멈춤 없으면 곧 다시 줄어듦)
                        self.ready = True
                elif now - self.last_ctrl > 0.5:
                    self.last_ctrl = now
                    body = struct.pack("<IBB", self.seed, self.D, self.n) + b"".join(g.encode() for g in self.guests) + bytes([self.comp, self.epoch & 255])
                    self._tx(b"S", body, True)
        elif not self.host and not self.started:
            if now - self.last_ctrl > 0.6:
                self.last_ctrl = now
                self._tx(b"J", bytes([1 if self.my_ready else 0, self.ver & 255, 1 if self.p2p_ready() else 0]), False)
            if self.got_m and now - self.m_rx > 8.0:
                self.closed_reason = "방장 연결이 끊겼어요"
        return self.started

    def p2p_ready(self):
        """전원 직접연결 됐나. 방장: 참가자 전원 + 참가자들이 자기 쪽도 다 됐다고 알려야 함."""
        f = getattr(self.tr, "p2p_all_ready", None)
        if f is None or not getattr(self.tr, "p2p_on", False):
            return True                       # 테스트용 메모리 전송 / P2P 를 끈 개발 실행
        if not self.host:
            return f()
        return bool(self.guests) and f(self.guests) and (self.n == 2 or all(self.guest_p2p.get(g) for g in self.guests))

    def close(self, notify=True):
        if notify and self.started and self.closed_reason is None:
            try:
                self._tx(b"Q", b"", True)
            except Exception:
                pass
            time.sleep(0.05)
        self.tr.close()

    # ---- 틱 진행 ----

    # ---- 재동기 (게스트가 요청 → 방장이 현재 상태를 통째로 보냄 → 게스트가 되돌려 받고 따라잡음) ----
    def request_resync(self, why=""):
        now = time.time()
        if self.host or now - self.rs_last_req < 2.5:
            return
        self.rs_last_req = now
        self.rs_times = [x for x in self.rs_times if now - x < 30.0] + [now]
        self.rs_buf = {}
        self._tx(b"W", b"", True)
        if len(self.rs_times) >= 6 and self.desync_at is None:
            self.desync_at = self.tick            # 여러 번 복구해도 계속 어긋날 때만 경고

    def service_resync(self, world):
        """(방장) 요청 온 게스트에게 지금 상태를 보낸다. 틱 사이에 호출."""
        if not self.host or not self.rs_want or not self.started:
            return
        wants, self.rs_want = self.rs_want, []
        try:
            extra = {"rng": self.sim_rng, "intro_until": self.intro_until, "last_round": self._last_round, "intro_total": self.intro_total}
            try:
                blob = rs_pack(world, extra, self._rs_bad_w, self._rs_bad_p)
            except Exception:
                self._rs_bad_w, self._rs_bad_p = set(), set()
                blob = rs_pack(world, extra, self._rs_bad_w, self._rs_bad_p)
        except Exception:
            return
        T = self.tick
        CH = 1000
        tot = (len(blob) + CH - 1) // CH
        for g in wants:
            for i in range(tot):
                pl = b"F" + bytes([self.epoch & 255, self.ids.get(g, 1) & 255]) + struct.pack("<IHH", T, i, tot) + blob[i * CH:(i + 1) * CH]
                self.tr.send(pl, True)
        self.resyncs += 1

    def apply_resync(self, world):
        """(게스트) 받은 방장 상태로 되돌리고, 내가 이미 지나간 틱은 저장된 입력으로 다시 시뮬레이션."""
        pend = self.rs_pending
        if self.host or pend is None:
            return False
        T, blob = pend
        if self.tick < T:
            return False                      # 아직 그 틱에 못 왔음 — 도착하면 적용
        self.rs_pending = None
        cur = self.tick
        if cur - T > KEEP_TICKS - 60:
            return False
        try:
            st = rs_unpack(world, blob)
        except Exception:
            return False
        for k, v in st["w"].items():
            world.__dict__[k] = v
        for p, pd in zip(world.players, st["p"]):
            p.__dict__.update(pd)
        x = st["x"]
        self.sim_rng = x.get("rng")
        self.intro_until = x.get("intro_until", self.intro_until)
        self._last_round = x.get("last_round", self._last_round)
        self.intro_total = x.get("intro_total", self.intro_total)
        self.tick = T
        self.hashes = {k: v for k, v in self.hashes.items() if k < T}
        for d in self.peer_hashes.values():
            for k in [k for k in d if k >= T]:
                d.pop(k, None)
        self._cmp_done = set()
        self._bad = 0
        self.snap_hist, self.host_snaps = {}, {}
        self._resim = True
        try:
            while self.tick < cur:
                step_world(self, world)
        finally:
            self._resim = False
        self.resyncs += 1
        self.desync_at = None if len(self.rs_times) < 6 else self.desync_at
        return True

    def input_margin(self, cap=40):
        t0 = self.tick
        m = cap
        for p in range(self.n):
            if p == self.pid:
                continue
            rem = self.remote.get(p, {})
            k = 0
            while k < m and (t0 + k) in rem:
                k += 1
            m = k
        return m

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
        if stalled_now and not getattr(self, "_was_stalled", False):      # 멈춤이 새로 시작될 때마다 (짧은 것도) 기록
            if not self.stall_marks or now - self.stall_marks[-1] > 0.25:
                self.stall_marks.append(now)
        self._was_stalled = stalled_now
        self.stall_marks = [x for x in self.stall_marks if now - x < 8.0]
        if not self.host or not self.started or self.pendD is not None or now - self.last_adapt < 0.3:
            return
        self.last_adapt = now
        worst = 0.0
        for g in self.guests:
            h = sorted(self.rtt_hist.get(g, [])[-12:])     # 최근 12개만: 릴레이 시절 옛 핑이 섞여 지연이 안 내려오던 문제
            if len(h) >= 6:
                # 핑은 P2P·릴레이 두 길로 다 보내서 답이 둘 다 표본에 섞인다 (릴레이 답은 수백ms). 입력은 빠른 길로 먼저 도착하므로
                # 느린 쪽 표본(상위)은 버리고 빠른 쪽 60% 안에서만 계산 → 지연이 500↔30 널뛰던 것 방지
                _lo = h[:max(4, int(len(h) * 0.6))]
                _p90 = _lo[-1]
                worst = max(worst, _p90 + 0.5 * max(0.0, _p90 - _lo[len(_lo) // 2]))
        if worst <= 0:
            return
        worst = max(worst, getattr(self.tr, "pair_rtt_ms", lambda: 0.0)())
        _pf = [self.my_frame_ms] + [v[1] for v in self.peer_stat.values() if now - v[2] < 3.0]
        worst += 2.0 * (max(0.0, min(30.0, max(_pf)) - 16.7) + 2.0)   # 60fps 못 내는 기기는 입력이 프레임 단위로 늦게 나감 → 그만큼 여유 (왕복 기준이라 ×2)
        base = delay_for_rtt(worst)
        tgt = base
        _ps = max([0] + [v[0] for v in self.peer_stat.values() if now - v[2] < 3.0])
        if len([x for x in self.stall_marks if now - x < 4.0]) >= 2 or _ps >= 2:     # 드문 튐 한 번엔 지연을 올리지 않는다
            tgt = max(tgt, min(self.D + 1, base + 3))      # 끊김이 반복돼도 핑 기준 +3틱 이상은 안 키움
        tgt = max(2, min(base + 4 if base < 20 else 60, tgt))     # 핑이 낮으면 지연도 낮게 고정 상한
        recent_stall = any(now - x < 6.0 for x in self.stall_marks) or _ps > 0
        up = tgt > self.D and (now - self.last_dchg > 1.0)
        down = tgt <= self.D - 1 and (now - self.last_dchg > 3.0) and (not recent_stall or self.D > tgt + 3)     # 목표보다 4틱 넘게 높으면 멈춤 기록이 있어도 내림 (지연 450ms 고착 방지)
        if up or down:
            self.last_dchg = now
            T = self.tick + 90
            self.pendD = (T, tgt)
            self._tx(b"D", struct.pack("<IB", T, tgt), True)

    def advance(self, local_bits_now):
        if self.pendD is None and self.pendQ:
            self.pendD = self.pendQ.pop(0)
        if self.pendD is not None and self.tick >= self.pendD[0]:
            self._apply_D()
        tgt = self.tick + self.D
        if tgt not in self.local:
            self.local[tgt] = local_bits_now
        if tgt > self.sent_upto:
            self.send_inputs(tgt)
            self.sent_upto = tgt
        return self.can_step()

    def bits_for_tick(self):
        t = self.tick
        out = []
        for p in range(self.n):
            out.append(self.local[t] if p == self.pid else self.remote[p][t])
        return out

    def _cmp_hash(self, t):
        """내 해시와 상대 해시를 비교. 같은 틱은 한 번만 판정하고, 연속 3번 어긋나야 desync 로 본다."""
        mine = self.hashes.get(t)
        if mine is None:
            return
        done = self.__dict__.setdefault("_cmp_done", set())
        for p, d in self.peer_hashes.items():
            ph = d.get(t)
            if ph is None or (t, p) in done:
                continue
            done.add((t, p))
            if len(done) > 200:
                for x in sorted(done)[:100]:
                    done.discard(x)
            if ph != mine:
                self._bad = getattr(self, "_bad", 0) + 1
                self.bad_total = getattr(self, "bad_total", 0) + 1
                if self._bad >= 2 and p == 0 and not self.host:
                    self.request_resync("hash")
            else:
                self._bad = 0

    # ---- 방장 기준 상태 보정 (0.5초마다): 기기마다 소수점 계산이 달라 생기는 미세한 어긋남을 계속 맞춘다 ----
    def _snap(self, world):
        out = []
        for p in world.players:
            v = getattr(p, "vel", None)
            out.append((float(p.pos.x), float(p.pos.y), float(p.hp), bool(p.alive), float(getattr(v, "x", 0.0)), float(getattr(v, "y", 0.0))))
        return out

    def _fix_from_host(self, world):
        if os.environ.get("BS_NOFIX") == "1":
            return
        pend = self.__dict__.get("host_snaps")
        if not pend:
            return
        hist = self.__dict__.get("snap_hist", {})
        for T in sorted(pend):
            mine = hist.get(T)
            if mine is None:
                if T < self.tick - 600:
                    del pend[T]
                continue
            theirs = pend.pop(T)
            if len(theirs) != len(mine) or len(world.players) != len(mine):
                continue
            n_fix = 0
            deltas = []
            _mism = False
            for p, (mx, my, mh, ma, mvx, mvy), (hx, hy, hh, ha, hvx, hvy) in zip(world.players, mine, theirs):
                if ma != ha:
                    _mism = True
                if ma != ha or not p.alive or not ma:
                    deltas.append((0.0, 0.0, 0.0, 0.0, 0.0))
                    continue
                dx, dy, dh = hx - mx, hy - my, hh - mh
                deltas.append((dx, dy, dh, hvx - mvx, hvy - mvy))
                v = getattr(p, "vel", None)
                if v is not None and (abs(hvx - mvx) > 1e-6 or abs(hvy - mvy) > 1e-6):
                    try:
                        v.x += hvx - mvx
                        v.y += hvy - mvy
                        n_fix += 1
                    except Exception:
                        pass
                if abs(dx) > 1e-4 or abs(dy) > 1e-4:
                    p.pos.x += dx
                    p.pos.y += dy
                    n_fix += 1
                if abs(dh) > 1e-3:
                    p.hp = max(0.0, min(getattr(p, "max_hp", p.hp + dh), p.hp + dh))
                    n_fix += 1
            self._ab = (getattr(self, "_ab", 0) + 1) if _mism else 0
            if self._ab >= 2:
                self._ab = 0
                self.request_resync("alive")
            if n_fix:
                self.fixes = getattr(self, "fixes", 0) + n_fix
                for k in [k for k in hist if k > T]:      # 보정 이후 기록에도 같은 만큼 반영
                    hist[k] = [(x + d[0], y + d[1], h + d[2], a, vx + d[3], vy + d[4]) for (x, y, h, a, vx, vy), d in zip(hist[k], deltas)]
                self.last_fix_t = time.time()
        return

    def finish_tick(self, world):
        t = self.tick
        if t % 10 == 0 and t > 0:           # 6번/초 호스트 기준 보정
            rec = self._snap(world)
            hist = self.__dict__.setdefault("snap_hist", {})
            hist[t] = rec
            for k in [k for k in hist if k < t - 900]:
                hist.pop(k, None)
            if self.host:
                pl = bytes([self.epoch & 255]) + struct.pack("<IB", t, len(rec)) + b"".join(
                    struct.pack("<ddddddB", x, y, h, vx, vy, 0.0, 1 if a else 0) for x, y, h, a, vx, vy in rec)
                self._tx(b"Z", pl)
            else:
                self._fix_from_host(world)
        self.local.pop(t - KEEP_TICKS, None)
        for p in self.remote:
            self.remote[p].pop(t - KEEP_TICKS, None)
        if t % 60 == 59:
            h = state_hash(world)
            self.hashes[t] = h
            if not getattr(self, "_resim", False):
                self._tx(b"C", bytes([self.epoch & 255]) + struct.pack("<II", t, h))
            self._cmp_hash(t)
            for old in [x for x in self.hashes if x < t - 600]:
                self.hashes.pop(old, None)
                for d in self.peer_hashes.values():
                    d.pop(old, None)
        self.tick += 1

# ----------------------------------------------------------------------------
# 상태 통째 복구 (재동기): 기기마다 부동소수 계산이 달라 생기는 어긋남을 방장 상태로 되돌려 맞춘다
# ----------------------------------------------------------------------------
import io as _io
import pickle as _pickle

_RS_SKIP_W = ("draw", "overlay", "cam", "shake", "flash", "skill_fx", "dc_", "subtitle", "damage_text", "parts", "kc", "font", "screen", "hud", "surf", "cache", "sound", "fps")
_RS_SKIP_P = ("draw", "surf", "portrait", "img", "sprite", "font", "cache", "sound")


class _RSPickler(_pickle.Pickler):
    def __init__(self, f, world):
        super().__init__(f, 4)
        self.world = world
        self.pidx = {id(p): i for i, p in enumerate(world.players)}
        self.hit_x = False

    def persistent_id(self, o):
        if o is self.world:
            return ("W", 0)
        i = self.pidx.get(id(o))
        if i is not None:
            return ("P", i)
        if isinstance(o, (pygame.Surface, pygame.font.Font)):
            self.hit_x = True
            return ("X", 0)
        if o is getattr(self.world, "grid", None):
            return ("G", 0)
        return None


class _RSUnpickler(_pickle.Unpickler):
    def __init__(self, f, world):
        super().__init__(f)
        self.world = world
        self.mod = sys.modules[type(world).__module__]

    def persistent_load(self, pid):
        k, i = pid
        if k == "W":
            return self.world
        if k == "P":
            return self.world.players[i]
        if k == "G":
            return getattr(self.world, "grid", None)
        return None

    def find_class(self, module, name):
        if module.split(".")[0] not in ("pygame", "builtins", "copyreg", "collections", "random", "math", "_codecs", "_collections_abc", "enum", "itertools", "functools"):
            m = self.mod.__dict__.get(name)
            if m is not None:
                return m
        return super().find_class(module, name)


def _rs_filter(world, d, skip, bad, good=None):
    out = {}
    for k, v in d.items():
        if not isinstance(k, str) or k in bad:
            continue
        if good is not None and k in good:
            out[k] = v
            continue
        if any(x in k.lower() for x in skip):
            bad.add(k)
            continue
        try:
            pk = _RSPickler(_io.BytesIO(), world)
            pk.dump(v)
            if pk.hit_x:
                bad.add(k)
                continue
        except Exception:
            bad.add(k)
            continue
        out[k] = v
        if good is not None:
            good.add(k)
    return out


_RS_GOOD = {"w": set(), "p": set()}


def rs_pack(world, extra, bad_w, bad_p):
    for fast in (True, False):
        gw = _RS_GOOD["w"] if fast else None
        gp = _RS_GOOD["p"] if fast else None
        if not fast:
            _RS_GOOD["w"].clear()
            _RS_GOOD["p"].clear()
        wd = _rs_filter(world, world.__dict__, _RS_SKIP_W, bad_w, gw)
        pds = []
        for p in world.players:
            pds.append(_rs_filter(world, p.__dict__, _RS_SKIP_P, bad_p, gp))
        bio = _io.BytesIO()
        pk = _RSPickler(bio, world)
        try:
            pk.dump({"w": wd, "p": pds, "x": extra})
        except Exception:
            if fast:
                continue
            raise
        if pk.hit_x and fast:
            continue
        return zlib.compress(bio.getvalue(), 1)
    raise RuntimeError("pack")


def rs_unpack(world, blob):
    return _RSUnpickler(_io.BytesIO(zlib.decompress(blob)), world).load()


def state_hash(world):
    sig = []
    for p in world.players:
        sig.append((int(round(p.pos.x / 2.0)), int(round(p.pos.y / 2.0)), int(round(p.hp / 2.0)), bool(p.alive)))  # 기기별 부동소수 오차에 둔감하게
    sig.append(int(world.time * 1000))
    sig.append((str(getattr(world, 'state', '')), int(getattr(world, 'round', 0) or 0)))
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
        if bits & B_SLIDE: s.add({"p1": K.K_x, "p2": K.K_RSHIFT, "p3": K.K_o}[name])
    return _VKeys(s)


def local_bits():
    try:
        import touchui
        return _cheat_bits(touchui.get_local_bits())
    except Exception:
        return 0


# ----------------------------------------------------------------------------
# 한 프레임 실행 (brawl.py 매치 루프에서 호출)
# ----------------------------------------------------------------------------
def _rating_msg(_rt):
    d = _rt.load()
    try:
        pid = int(str(d.get("pid", "0")), 16) & 0xFFFF
    except Exception:
        pid = 0
    return struct.pack("<HH", min(65535, int(d["rating"])), pid)


def step_world(sess, world):
    """세션이 허락한 만큼 한 틱 시뮬레이션."""
    bl = sess.bits_for_tick()
    _cheat_step(sess, world)
    if TEAM_N[0]:
        _b = []
        for _t in (0, 1):
            _o = slot_owner(world, _t)
            _b.append(bl[_o] if _o is not None and _o < len(bl) else 0)
        bl = _b
    orig = pygame.key.get_pressed
    pygame.key.get_pressed = lambda: keys_from_bits(world, bl)
    _out = random.getstate()
    _sim = sess.__dict__.get("sim_rng")
    if _sim is None:
        _sim = random.Random((sess.seed or 0) ^ 0x51D7).getstate()
    random.setstate(_sim)
    try:
        world.fps = float(TICK_HZ)
        if sess.tick >= getattr(sess, "intro_until", 0):
            world.update(DT)
    finally:
        pygame.key.get_pressed = orig
        sess.sim_rng = random.getstate()
        random.setstate(_out)
    rd = getattr(world, "round", None)
    _lr = getattr(sess, "_last_round", None)
    if rd != _lr:
        if _lr is not None and getattr(world, "state", "") == "playing":
            sess.intro_until = sess.tick + 1 + INTRO_ROUND         # 새 라운드 시작 연출
            sess.intro_t0 = None
            sess.intro_total = INTRO_ROUND / 60.0
        sess._last_round = rd
    sess.finish_tick(world)


def run_frame(sess, world, screen, font, clock):
    """반환: 'run' | 'leave'"""
    now = time.perf_counter()
    if sess.last_t is None:
        sess.last_t = now
    elapsed = min(0.25, now - sess.last_t)
    sess.last_t = now
    sess.pump()
    # 시간 맞추기(GGPO 방식): 내가 상대보다 앞서 있으면(내 입력 버퍼가 상대 것보다 얇으면) 살짝만 늦춰서
    # 상대가 따라오게 한다 → 버퍼가 바닥나 '딱' 멈추는 대신 부드럽게 맞춰짐. 실제 시간보다 빨라지진 않음.
    _spd = 1.0
    if sess.started:
        _mg = sess.input_margin()
        _me = getattr(sess, "my_margin", None)
        sess.my_margin = float(_mg) if _me is None else _me * 0.88 + _mg * 0.12
        _tn = time.time()
        _rm = [v[3] / 4.0 for v in sess.peer_stat.values() if _tn - v[2] < 1.2 and len(v) > 3]
        if _rm:
            _adv = (max(_rm) - sess.my_margin) / 2.0
            if _adv > 0.7:
                _spd = 1.0 - min(0.10, 0.035 * (_adv - 0.45))
    sess.acc += elapsed * TICK_HZ * _spd

    if getattr(world, "cam_control", None) is None:
        world.cam_control = _pctl(sess.pid)
    for ev in pygame.event.get():
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE) and sess.n == 2 and sess.started and world.state != "match_over":
            _fr = _forfeit(sess, world, True)          # ESC = 닷지(패배+벌점) 후 같은 방으로 복귀
            try:
                sess._tx(b"H", b"", True)
                time.sleep(0.05)
            except Exception:
                pass
            sess.result = None
            sess.reset_for_rematch()
            sess.rematch_ok = True
            if _fr is not None:
                try:
                    import rating as _rt
                    _rt.show_blocking(screen, _fr, 6.0)
                except Exception:
                    pass
            return "leave"
        if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE)):
            _fr = _forfeit(sess, world, True)
            sess.close()
            if _fr is not None:
                try:
                    import rating as _rt
                    _rt.show_blocking(screen, _fr, 6.0)
                except Exception:
                    pass
            return "leave"
        try:
            import touchui as _tu0
            _ov = _tu0.OVERLAY
        except Exception:
            _ov = False
        if not _ov:
            pin_handle(sess, ev, screen.get_width())
    _touch_taps(sess, screen.get_width())

    sess.pump()
    sess.service_resync(world)
    sess.apply_resync(world)
    t_now = time.time()
    if t_now - getattr(sess, "last_rr", 0.0) > 1.5 and sess.n == 2:
        sess.last_rr = t_now
        try:
            import rating as _rt
            sess._tx(b"R", _rating_msg(_rt))
        except Exception:
            pass
    if t_now >= sess.next_ping:
        sess.next_ping = t_now + 0.06
        sess._tx(b"P", struct.pack("<d", t_now))
    if t_now - sess.last_gstat > 0.25 and sess.started:
        sess.last_gstat = t_now
        _st = len([x for x in sess.stall_marks if t_now - x < 6.0])
        sess._tx(b"G", bytes([sess.epoch & 255, min(255, _st), int(max(0, min(255, sess.my_frame_ms))), int(max(0, min(250, 4.0 * (getattr(sess, "my_margin", 0) or 0))))]))
    if getattr(sess, "dodged", False) and sess.started and world.state != "match_over":
        _fr = _forfeit(sess, world, False)             # 상대가 닷지 → 내 승리, 같이 방으로
        sess.result = None
        sess.reset_for_rematch()
        sess.rematch_ok = True
        if _fr is not None:
            try:
                import rating as _rt
                _rt.show_blocking(screen, _fr, 6.0)
            except Exception:
                pass
        else:
            notice(screen, font, "상대가 닷지했어요")
        return "leave"
    if sess.closed_reason:
        _fr = _forfeit(sess, world, False) if sess.closed_reason == "상대가 방을 나갔어요" else None
        sess.close(notify=False)
        if _fr is not None:
            try:
                import rating as _rt
                _rt.show_blocking(screen, _fr, 6.0)
            except Exception:
                pass
        else:
            notice(screen, font, sess.closed_reason)
        return "leave"
    if t_now - sess.last_rx > 15.0:
        _fr = _forfeit(sess, world, False)
        sess.close(notify=False)
        if _fr is not None:
            try:
                import rating as _rt
                _rt.show_blocking(screen, _fr, 6.0)
            except Exception:
                pass
        else:
            notice(screen, font, "상대와 연결이 끊겼어요 (15초 무응답)")
        return "leave"

    if sess.n == 2 and sess.tick == 1 and not getattr(sess, "_pend_set", False):
        sess._pend_set = True
        try:
            import rating as _rt
            _rt.begin_match(getattr(sess, "opp_rating", None))
        except Exception:
            pass
    steps = 0
    stalled = False
    _maxst = 2 if sess.acc < 6 else (5 if sess.acc < 20 else 12)   # 밀렸을 때 한 번에 몰아치지 않고 부드럽게 따라잡기
    while sess.acc >= 1.0 and steps < _maxst:
        if steps:
            sess.pump()
            sess.service_resync(world)
        ok = sess.advance(local_bits())
        if not ok and steps == 0:
            # 입력이 아직 안 왔으면 프레임 끝까지 기다리지 말고 최대 12ms 동안 바로바로 확인 (프레임 지연 제거)
            t_end = time.perf_counter() + 0.004
            while not ok and time.perf_counter() < t_end:
                time.sleep(0.0005)
                sess.pump()
                ok = sess.advance(local_bits())
        if not ok:
            stalled = True
            break
        step_world(sess, world)
        sess.acc -= 1.0
        steps += 1
        if world.state == "match_over":
            sess.over_ticks += 1
            if getattr(sess, "result", None) is None and sess.n == 2:
                try:
                    import rating as _rt
                    mw = getattr(world, "match_winner", None)
                    team = sess.pid or 0
                    rs = 0.5 if mw in (None, -1) else (1.0 if mw == team else 0.0)
                    sess.result = _rt.apply(rs, getattr(sess, "opp_rating", None), True)
                    _rt._conf.clear()
                except Exception:
                    sess.result = {"skip": True}
    sess.adapt(stalled)
    if stalled:
        sess.acc = min(sess.acc, 1.5)
        sess.stall_frames += 1
        sess.stall_time += elapsed
        if t_now - sess.last_resend > 0.05 and sess.sent_upto >= 0:
            sess.last_resend = t_now
            sess.send_inputs(sess.sent_upto, min(250, 2 * sess.D + 24))
        if sess.stall_since is None:
            sess.stall_since = t_now
    else:
        sess.stall_since = None
    if world.state == "match_over" and sess.over_ticks > 360:
        sess.result = None
        sess.reset_for_rematch()
        sess.rematch_ok = True
        return "leave"

    # 뒤처졌으면(틱이 밀림) 이번 프레임 그리기는 건너뛰어 따라잡는다 (단, 0.12초 넘게 안 그리진 않음)
    if sess.acc >= 2.0 and (time.time() - sess.last_draw) < 0.12:
        return "run"
    _since = time.time() - sess.last_draw
    if steps == 0 and world.state != "match_over" and _since < (0.05 if stalled else 0.1):
        _w = (1.0 - sess.acc) / (TICK_HZ * max(0.5, _spd)) if not stalled else 0.002
        time.sleep(max(0.0, min(0.004, _w - 0.0005)))
        return "run"
    _fs = time.perf_counter()
    sess.last_draw = time.time()
    # 그리기 (그리기에서 쓰는 random 이 시뮬레이션 난수열을 건드리지 않게 보존)
    st = random.getstate()
    screen.fill((0, 0, 0))
    _PIN_IN_NET[0] = True
    _dn = time.perf_counter()
    _di = _dn - getattr(sess, "_last_dn", _dn - 1.0 / 60)
    sess._last_dn = _dn
    sess.render_fps = getattr(sess, "render_fps", 60.0) * 0.9 + (1.0 / max(1e-3, _di)) * 0.1
    world.fps = min(240.0, sess.render_fps)          # 화면 FPS 표시용 (시뮬은 step_world 에서 매번 60 으로 되돌림)
    _in_intro = sess.n == 2 and sess.tick < getattr(sess, "intro_until", 0) and world.state != "match_over"
    _ic = getattr(sess, "_intro_cache", None)
    sess._intro_n = getattr(sess, "_intro_n", 0) + 1
    if _in_intro and _ic is not None and _ic.get_size() == screen.get_size() and sess._intro_n % 2 == 0:
        screen.blit(_ic, (0, 0))               # 시작 VS 연출 중엔 뒤 배경(월드)을 2프레임에 1번만 새로 그림 → 초반 FPS 저하 완화
        _PIN_IN_NET[0] = False
        random.setstate(st)
    else:
        world.draw()
        _PIN_IN_NET[0] = False
        random.setstate(st)
        draw_hud(sess, world, screen, font, stalled)
        if _in_intro:
            try:
                sess._intro_cache = screen.copy()
            except Exception:
                sess._intro_cache = None
        elif _ic is not None:
            sess._intro_cache = None
    if sess.n == 2 and sess.tick < getattr(sess, "intro_until", 0) and world.state != "match_over":
        if sess.intro_t0 is None:
            sess.intro_t0 = time.time()
        _it = (sess.intro_until - sess.tick) / 60.0          # 남은 시간 기준 (틱과 같이 흘러 동기 유지)
        try:
            draw_matchup(sess, world, screen, max(0.0, sess.intro_total - _it), sess.intro_total)
        except Exception:
            pass
    draw_pins(sess, world, screen)
    draw_pin_ui(sess, screen)
    if TEAM_N[0]:
        try:
            _mt = (sess.pid or 0) % 2
            _o = slot_owner(world, _mt)
            if _o == sess.pid:
                _bt, _bc = "내 차례! 조종 중", (120, 235, 150)
            elif _o is None:
                _bt, _bc = "AI 팀원이 조종 중 · 관전", (200, 200, 230)
            else:
                _bt, _bc = "팀원 P%d 조종 중 · 관전" % (_o + 1), (170, 200, 255)
            _f = _pin_font(30)
            _tx = _f.render(_bt, True, _bc)
            _bg = pygame.Surface((_tx.get_width() + 40, _tx.get_height() + 12), pygame.SRCALPHA)
            pygame.draw.rect(_bg, (8, 10, 24, 170), _bg.get_rect(), border_radius=14)
            _bg.blit(_tx, (20, 6))
            screen.blit(_bg, (screen.get_width() // 2 - _bg.get_width() // 2, 70))
        except Exception:
            pass
    _res = getattr(sess, "result", None)
    if world.state == "match_over" and _res and not _res.get("skip"):
        try:
            import rating as _rt
            _rt.draw_result(screen, _res)
            left = max(0, int((360 - sess.over_ticks) / 60.0 + 0.99))
            _rt._txt(screen, "다음 판 준비 %d초 · ESC로 나가기" % left, 28, (150, 165, 210), (screen.get_width() // 2, screen.get_height() - 56), bold=False)
        except Exception:
            pass
    pygame.display.flip()
    clock.tick(0)                 # 프레임 제한 없음
    _fd = (time.perf_counter() - now) * 1000.0         # 이번 프레임 전체(시뮬+그리기+화면 전송)
    sess.my_frame_ms = sess.my_frame_ms * 0.9 + min(80.0, _fd) * 0.1
    return "run"


def _forfeit(sess, world, i_left, screen=None):
    """중도 이탈 레이팅 처리. i_left: 내가 나감(패배+벌점) / False: 상대가 나감(승리)."""
    if sess.n != 2 or not sess.started or getattr(sess, "result", None) is not None or world.state == "match_over":
        return None
    if sess.tick < 90:                      # 시작 직후 취소는 기록 안 함
        try:
            import rating as _rt
            _rt.clear_pending()
        except Exception:
            pass
        return None
    try:
        import rating as _rt
        opp = getattr(sess, "opp_rating", None)
        if i_left:
            res = _rt.apply(0.0, opp, True, reason="중도 이탈", penalty=6)
        else:
            res = _rt.apply(1.0, opp, True, reason="상대 이탈")
        sess.result = res
        return res
    except Exception:
        return None


def _my_fighter(sess, world):
    ctrl = _pctl(sess.pid)
    best = None
    for p in getattr(world, "players", []):
        if getattr(p, "control", None) == ctrl and getattr(p, "alive", False):
            best = p
    return best


PINS = ["따봉", "역따봉", "하트", "ㅋㅋ", "ㅠㅠ", "빡침", "GG",
        "활짝", "윙크", "멘붕", "쿨", "졸림", "사랑", "놀람", "분노", "눈물",
        "우쭐", "별눈", "해골", "왕관", "불타오른다", "ㅇㅈ", "ㄱㄱ"]
_N_BASE, _N_EXTRA = 7, 16
try:
    import rating as _rt0
    PINS += ["티어 · " + t[0] for t in _rt0.TIERS]
except Exception:
    pass
_PIN_IN_NET = [False]

# 방 모드 (2번부터는 온라인 전용)
ROOM_MODES = [
    ("1대1 랜덤", "랜덤 브롤러 3명 · 랜덤 모드 · 평지 맵"),
    ("경쟁전", "경쟁전: 룰렛 → 밴 3 → 픽 3:3 → 로드아웃"),
    ("원샷", "온라인 전용 · 모든 공격 대미지 4배! 한두 방이면 끝"),
    ("3팀 난전", "온라인 전용 · 3명이 각자 한 팀 · 랜덤 모드 · 평지 맵 (방장 포함 3명 필요)"),
]
ONLINE_MOD = [0]
TEAM_N = [0]          # 3명 이상 온라인 팀전이면 인원수 (0 = 아님)


def team_members(n):
    """pid 짝수 = 블루팀, 홀수 = 레드팀. 인원이 모자란 팀은 None(AI) 으로 채워 인원을 맞춤."""
    m = [[p for p in range(n) if p % 2 == 0], [p for p in range(n) if p % 2 == 1]]
    k = max(len(m[0]), len(m[1]))
    for t in (0, 1):
        while len(m[t]) < k:
            m[t].append(None)
    return m


def _active(world, team):
    for p in getattr(world, "players", []):
        if p.team == team and p.alive and getattr(p, "is_human", False) and p.archetype != "heist_safe":
            return p
    return None


def slot_owner(world, team, n=None):
    """팀의 지금 출전 브롤러를 조종하는 pid (None = AI)"""
    n = n or TEAM_N[0]
    mem = team_members(n)[team]
    p = _active(world, team)
    if p is None:
        return mem[0]
    try:
        lu = world.competitive_data["lineups"][team]
        si = list(lu).index(p.archetype)
    except Exception:
        si = 0
    return mem[si % len(mem)]


def team_flags(world):
    if not TEAM_N[0]:
        return
    for t in (0, 1):
        p = _active(world, t)
        if p is not None:
            p.net_ai = slot_owner(world, t) is None


def _pctl(pid):
    if TEAM_N[0]:
        return ("wasd", "arrows")[(pid or 0) % 2]
    return ("wasd", "arrows", "gvbn")[min(pid or 0, 2)]
_MODS = {2: (4.0, 1.0, 1.0), 3: (1.0, 3.0, 1.0), 4: (1.0, 1.0, 1.6), 5: (1.0, 1.0, 1.0), 6: (1.6, 0.7, 1.25)}   # (대미지, 체력, 속도)


def mod_apply(world):
    """온라인 전용 모드 배율을 새로 나온 브롤러에게 적용 (양쪽 기기 같은 틱에 같은 결과)."""
    m = _MODS.get(ONLINE_MOD[0])
    if not m:
        return
    world.mod_dmg = m[0]
    for p in world.players:
        if getattr(p, "_mod_on", False) or p.archetype in ("heist_safe",):
            continue
        p._mod_on = True
        if m[1] != 1.0:
            p.max_hp = p.max_hp * m[1]
            p.hp = p.hp * m[1]
        if m[2] != 1.0 and getattr(p, "speed", 0):
            p.speed = p.speed * m[2]
_PIN_UI = {"open": False}
_PIN_BTN = [None]


def _pin_font(sz):
    return _dy.font(sz, True)


# ----------------------------------------------------------------------------
# 매치업 소개 카드 (경기/라운드 시작마다)
# ----------------------------------------------------------------------------
INTRO_FIRST = 170          # 첫 판 연출 틱 (약 2.8초)
INTRO_ROUND = 110          # 다음 라운드 연출 틱
_PORTRAITS = {}


def _portrait(p, size):
    key = (id(p), getattr(p, "archetype", ""), size)
    im = _PORTRAITS.get(key)
    if im is not None:
        return im
    surf = pygame.Surface((240, 240), pygame.SRCALPHA)
    ok = False
    if getattr(p, "archetype", "") != "death_creator":
        ox, oy = p.pos.x, p.pos.y
        st = random.getstate()
        try:
            p.pos.x, p.pos.y = 120, 134
            p.draw(surf)
            ok = True
        except Exception:
            ok = False
        finally:
            p.pos.x, p.pos.y = ox, oy
            random.setstate(st)
    if not ok:                                   # 그릴 수 없는 브롤러는 팀 색 원 + 얼굴
        col = (90, 170, 255) if p.team == 0 else ((255, 110, 110) if p.team == 1 else (120, 230, 120))
        pygame.draw.circle(surf, (20, 20, 30), (120, 130), 62)
        pygame.draw.circle(surf, col, (120, 130), 56)
        for sx in (-1, 1):
            pygame.draw.circle(surf, (255, 255, 255), (120 + sx * 20, 120), 12)
            pygame.draw.circle(surf, (20, 20, 30), (120 + sx * 20, 122), 6)
    crop = surf.subsurface(pygame.Rect(120 - 52, 138 - 52, 104, 104)).copy() if ok else surf.subsurface(pygame.Rect(30, 40, 180, 180)).copy()
    im = pygame.transform.smoothscale(crop, (size, size))
    if len(_PORTRAITS) > 40:
        _PORTRAITS.clear()
    _PORTRAITS[key] = im
    return im


_TEAM_CARD = {0: ((255, 176, 70), (140, 58, 20), (255, 225, 120)),
              1: ((236, 70, 80), (110, 18, 40), (255, 150, 140)),
              2: ((90, 210, 120), (20, 90, 50), (190, 255, 190))}


def _tier_deco(screen, card, body, _rt, ti, tt, a):
    """카드 위 티어 장식: 티어가 높을수록 테두리·광채·불꽃·빛줄기가 화려해진다."""
    if a < 0.3:
        return
    n = len(_rt.TIERS)
    col = _rt.tier_color(ti, tt)
    ti = int(round(ti * 26.0 / max(1, n - 1)))
    n = 27
    k = ti / float(n - 1)                                     # 0.0 ~ 1.0
    W_, H_ = screen.get_size()
    cw, ch = card.w, card.h
    # 바깥 광채
    gl = pygame.Surface((cw + 120, ch + 120), pygame.SRCALPHA)
    off = (60 - card.x, 60 - card.y)
    pts = [(px + off[0], py + off[1]) for px, py in body]
    pulse = 0.65 + 0.35 * math.sin(tt * 4 + ti)
    layers = 2 + ti // 5
    for q in range(layers, 0, -1):
        pygame.draw.polygon(gl, (*col, int((30 + 70 * k) * pulse / q)), pts, 6 + q * 7)
    screen.blit(gl, (card.x - 60, card.y - 60))
    # 티어색 테두리 (높을수록 두껍고 이중)
    bw = 3 + ti // 5
    pygame.draw.polygon(screen, col, body, bw)
    if ti >= 9:
        inner = [(card.centerx + (px - card.centerx) * 0.965, card.centery + (py - card.centery) * 0.94) for px, py in body]
        pygame.draw.polygon(screen, (255, 255, 255), inner, 1)
    # 흐르는 빛 띠
    if ti >= 2:
        sw = (tt * (0.6 + 0.5 * k)) % 1.8 - 0.4
        bx = card.x - 60 + (cw + 120) * sw
        band = pygame.Surface((cw, ch), pygame.SRCALPHA)
        pygame.draw.polygon(band, (255, 255, 255, int(50 + 60 * k)), [(bx - card.x, 0), (bx - card.x + 50, 0), (bx - card.x - 10, ch), (bx - card.x - 60, ch)])
        _mkk = ("mk", cw, ch)
        mk = _MU_CACHE.get(_mkk)
        if mk is None:
            mk = pygame.Surface((cw, ch), pygame.SRCALPHA)
            pygame.draw.polygon(mk, (255, 255, 255, 255), [(px - card.x, py - card.y) for px, py in body])
            _MU_CACHE[_mkk] = mk
        band.blit(mk, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        screen.blit(band, card.topleft)
    # 솟아오르는 불꽃/별가루
    cnt = min(70, 2 + int(ti * 2.6))
    for q in range(cnt):
        sp = 0.35 + (q * 37 % 100) / 100.0 * 0.9
        px = card.x + ((q * 131 + 17) % cw)
        py = card.bottom - ((tt * 70 * sp + q * 53) % (ch + 30))
        rr = 1 + (q % 3 if ti < 14 else 1 + q % 3)
        al = int(255 * max(0.0, min(1.0, (py - card.y) / max(1.0, ch))) * 0.9)
        dot = pygame.Surface((rr * 4, rr * 4), pygame.SRCALPHA)
        pygame.draw.circle(dot, (*col, al), (rr * 2, rr * 2), rr * 2)
        pygame.draw.circle(dot, (255, 255, 255, al), (rr * 2, rr * 2), max(1, rr))
        screen.blit(dot, (px - rr * 2, py - rr * 2))
    # 모서리 보석 (6+) / 별 폭죽 (15+)
    if ti >= 6:
        for cxp, cyp in ((card.x + 24, card.y + 8), (card.right - 6, card.y + 8), (card.x + 4, card.bottom - 8), (card.right - 26, card.bottom - 8)):
            pygame.draw.polygon(screen, (255, 255, 255), [(cxp, cyp - 10), (cxp + 7, cyp), (cxp, cyp + 10), (cxp - 7, cyp)])
            pygame.draw.polygon(screen, col, [(cxp, cyp - 7), (cxp + 5, cyp), (cxp, cyp + 7), (cxp - 5, cyp)])
    if ti >= 15:
        for q in range(2):
            ang = tt * 1.2 + q * math.pi
            sx = card.centerx + math.cos(ang) * cw * 0.46
            sy = card.centery + math.sin(ang) * ch * 0.46
            pts2 = _rt._star_pts(sx, sy, 13 + ti // 3, 5, ang)
            pygame.draw.polygon(screen, (255, 255, 255), pts2)
    # 입장 순간 번쩍임 (8+)
    if ti >= 8 and 0.25 < tt < 0.6:
        fl = pygame.Surface((cw, ch), pygame.SRCALPHA)
        pygame.draw.polygon(fl, (255, 255, 255, int(190 * (1.0 - (tt - 0.25) / 0.35))), [(px - card.x, py - card.y) for px, py in body])
        screen.blit(fl, card.topleft)


class _FP:
    def __init__(self, team, x, y, ctrl):
        self.team = team
        self.pos = pygame.math.Vector2(x, y)
        self.alive = True
        self.control = ctrl
        self.archetype = "preview"


class _FS:
    pass


def preview_matchup(screen, ti):
    """전적 화면: 티어를 눌러 그 티어 카드로 매치업 연출을 체험."""
    import rating as _rt
    lo = _rt.TIERS[ti][1]
    hi = _rt.tier_hi(ti)
    mid = int((lo + hi) / 2) if hi else lo + 150
    sess = _FS()
    sess.pid = 0
    sess.n = 2
    sess.fake_my_rating = mid
    sess.fake_opp_rating = mid
    sess.opp_pid = 0xA1B2
    world = _FS()
    world.players = [_FP(0, 300, 540, "wasd"), _FP(1, 1600, 540, "arrows")]
    bg = screen.copy()
    clk = pygame.time.Clock()
    total = 3.6
    t0 = time.time()
    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                return
            if ev.type == pygame.MOUSEBUTTONDOWN and time.time() - t0 > 0.6:
                return
        t = time.time() - t0
        if t > total + 0.2:
            t0 = time.time()                      # 끝나면 처음부터 다시 (닫을 때까지 반복)
            continue
        screen.blit(bg, (0, 0))
        draw_matchup(sess, world, screen, t, total)
        f = _pin_font(26)
        tx = f.render("화면을 누르면 닫혀요 · %s" % _rt.TIERS[ti][0], True, (200, 210, 240))
        screen.blit(tx, (screen.get_width() // 2 - tx.get_width() // 2, screen.get_height() - 50))
        pygame.display.flip()
        clk.tick(60)


_MU_CACHE = {}


def draw_matchup(sess, world, screen, t, total):
    """t: 연출 시작 후 초, total: 전체 길이(초)"""
    import rating as _rt
    W, H = screen.get_size()
    out = max(0.0, (t - (total - 0.4)) / 0.4)            # 끝나기 0.4초 전부터 빠져나감
    alpha_bg = min(1.0, t / 0.25) * (1.0 - out)
    _ck = _MU_CACHE.get("ov")
    if _ck is None or _ck.get_size() != (W, H):
        _ck = pygame.Surface((W, H)); _ck.fill((4, 6, 16)); _MU_CACHE["ov"] = _ck          # 매 프레임 새로 만들던 전체화면 투명판 → 한 번만 만들고 투명도만 바꿔 씀
    _ck.set_alpha(int(185 * alpha_bg))
    screen.blit(_ck, (0, 0))
    teams = {}
    for p in getattr(world, "players", []):
        teams.setdefault(p.team, []).append(p)
    keys = sorted(teams)
    if not keys:
        return
    my_pid = sess.pid or 0
    my_team = None
    mine = _my_fighter(sess, world)
    if mine is not None:
        my_team = mine.team
    my_rt = getattr(sess, "fake_my_rating", None)
    if my_rt is None:
        try:
            my_rt = _rt.my_rating()
        except Exception:
            pass
    my_id = None
    try:
        my_id = _rt.pid_text()
    except Exception:
        pass
    opp_rt = getattr(sess, "fake_opp_rating", None)
    if opp_rt is None:
        opp_rt = getattr(sess, "opp_rating", None)
    opp_id = getattr(sess, "opp_pid", None)
    rows = len(keys)
    two = rows == 2
    cw = int(min(430, (W - 200) / max(3, max(len(v) for v in teams.values())) - 20))
    ch = int(H * (0.31 if two else 0.36))
    for ri, tm in enumerate(keys):
        ps = teams[tm]
        c_top, c_bot, c_hi = _TEAM_CARD.get(tm, _TEAM_CARD[0])
        n = len(ps)
        gap = 26
        total_w = n * cw + (n - 1) * gap
        y0 = int(H * 0.12) if (two and ri == 0) else (int(H * 0.56) if two else int(H * 0.30))
        slide_dir = -1 if (ri % 2 == 0) else 1
        for ci, p in enumerate(ps):
            delay = 0.12 + ri * 0.18 + ci * 0.1
            a = _spring((t - delay) / 0.62)
            if out > 0:
                a = 1.0 - out
            if a <= 0.01:
                continue
            x = W // 2 - total_w // 2 + ci * (cw + gap)
            x = int(x + slide_dir * (1.0 - min(a, 1.0)) * W * 0.7)
            pop = 1.0 + 0.0 * a
            y = y0
            card = pygame.Rect(x, y, cw, ch)
            # 평행사변형 카드
            sk = 22
            body = [(card.x + sk, card.y), (card.right, card.y), (card.right - sk, card.bottom), (card.x, card.bottom)]
            _sk = ("sh", cw, ch)
            sh = _MU_CACHE.get(_sk)
            if sh is None:
                sh = pygame.Surface((cw + 60, ch + 60), pygame.SRCALPHA)
                _b0 = [(card.x + sk, card.y), (card.right, card.y), (card.right - sk, card.bottom), (card.x, card.bottom)]
                pygame.draw.polygon(sh, (0, 0, 0, 110), [(px - card.x + 36, py - card.y + 38) for px, py in _b0])
                _MU_CACHE[_sk] = sh
            screen.blit(sh, (card.x - 30, card.y - 30))
            _gk = ("bg", tm, cw, ch)
            _gb = _MU_CACHE.get(_gk)
            if _gb is None:                                   # 그라데이션 + 평행사변형 마스크는 매 프레임 같으므로 캐시
                _gb = pygame.Surface((cw, ch), pygame.SRCALPHA)
                for j in range(ch):
                    fr = j / ch
                    col = tuple(int(c_top[k] * (1 - fr) + c_bot[k] * fr) for k in range(3))
                    pygame.draw.line(_gb, col, (0, j), (cw, j))
                _MU_CACHE[_gk] = _gb
            cs = _gb.copy()
            for q in range(5):                            # 빛줄기 무늬
                bx = int(((t * 60 + q * 120) % (cw + 200)) - 100)
                pygame.draw.polygon(cs, (*c_hi, 34), [(bx, 0), (bx + 40, 0), (bx - 30, ch), (bx - 70, ch)])
            _mkk = ("mk", cw, ch)
            mk = _MU_CACHE.get(_mkk)
            if mk is None:
                mk = pygame.Surface((cw, ch), pygame.SRCALPHA)
                pygame.draw.polygon(mk, (255, 255, 255, 255), [(px - card.x, py - card.y) for px, py in body])
                _MU_CACHE[_mkk] = mk
            cs.blit(mk, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            # 초상화
            ps_ = int(ch * 0.92)
            pim = _portrait(p, ps_)
            cs.blit(pim, (cw // 2 - ps_ // 2, int(ch * 0.02) - int(6 * math.sin(t * 3 + ci))))
            # 이름판
            pygame.draw.polygon(cs, (8, 8, 12, 235), [(0, int(ch * 0.78)), (cw - sk, int(ch * 0.78)), (cw - sk - 18, ch), (0, ch)])
            is_me = (p is mine) or (mine is None and ci == 0 and p.team == 0 and my_pid == 0)
            if is_me:
                nm, rt_, idt = "나", my_rt, my_id
            else:
                nm, rt_, idt = "상대", opp_rt, ("#%04X" % opp_id if opp_id is not None else "")
            nf = _pin_font(max(20, int(ch * 0.095)))
            tf = _pin_font(max(16, int(ch * 0.075)))
            ntxt = nf.render("%s %s" % (nm, idt), True, (255, 255, 255))
            cs.blit(ntxt, (24, int(ch * 0.765)))
            if rt_ is not None:
                lab = _rt.tier_label(rt_)
                tcol = _rt.TIERS[_rt.tier_of(rt_)][2]
                ttxt = tf.render("%s · %d" % (lab, rt_), True, tcol)
            else:
                ttxt = tf.render("티어 확인 중", True, (170, 175, 200))
            cs.blit(ttxt, (24, ch - ttxt.get_height() - 10))
            if is_me:
                pygame.draw.polygon(cs, (*c_hi, 255), [(0, 0), (cw // 2, 0), (cw // 2 - 20, 8), (0, 8)])
            cs.set_alpha(int(255 * min(1.0, a * 1.6)))
            screen.blit(cs, (card.x, card.y))
            pygame.draw.polygon(screen, (255, 255, 255) if is_me else (20, 16, 20), body, 5 if is_me else 3)
            if rt_ is not None:
                try:
                    _tier_deco(screen, card, body, _rt, _rt.tier_of(rt_), t - delay, a)
                except Exception:
                    pass
            # 티어 엠블럼 + 별 (카드 위로 튀어나옴)
            ek = _spring((t - delay - 0.25) / 0.5)
            if ek > 0.02 and rt_ is not None and out <= 0:
                er = int((40 + 0.9 * _rt.tier_of(rt_)) * min(1.15, ek))
                try:
                    _rt.draw_emblem(screen, card.right - er * 1.5 - 18, card.y + er * 1.15 + 6, er, _rt.tier_of(rt_), t)
                except Exception:
                    pass
    # VS
    vk = _spring((t - 0.55) / 0.5)
    if two and vk > 0.02 and out <= 0:
        f = _pin_font(int(110 * min(1.2, vk)))
        shake = int(4 * math.sin(t * 40) * max(0.0, 1 - (t - 0.55) * 2))
        for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4), (5, 5)):
            o = f.render("VS", True, (10, 10, 20))
            screen.blit(o, o.get_rect(center=(W // 2 + dx + shake, int(H * 0.50) + dy)))
        v = f.render("VS", True, (255, 255, 255))
        screen.blit(v, v.get_rect(center=(W // 2 + shake, int(H * 0.50))))
    # 카운트다운
    left = max(0.0, total - 0.4 - t)
    num = int(left) + 1
    if left > 0 and t > 0.5:
        frac = left - int(left)
        f = _pin_font(int(96 * (1.0 + 0.3 * frac)))
        lab = _pin_font(34).render("경기 시작까지", True, (255, 255, 255))
        screen.blit(lab, (W - 90 - lab.get_width(), int(H * 0.84)))
        nn = f.render(str(min(3, num)), True, (255, 225, 110))
        screen.blit(nn, (W - 90 - nn.get_width(), int(H * 0.84) + 28))



def _w2s(world, x, y):
    """월드 좌표 -> 실제 화면 좌표 (카메라 확대 고려)"""
    if getattr(world, "_cam_on", False):
        r = getattr(world, "_cam_rect", None)
        if r is not None:
            z = world.CAM_ZOOM
            return (x - r.x) * z, (y - r.y) * z, z
    return x, y, 1.0


def _heart_pts(cx, cy, r, n=56):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * r / 17.0, cy - y * r / 17.0))
    return pts


def _lerpc(a, b, t):
    return (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t))


def _sparkle(c, x, y, r, col):
    pygame.draw.polygon(c, col, [(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y), (x + r * 0.28, y + r * 0.28),
                                 (x, y + r), (x - r * 0.28, y + r * 0.28), (x - r, y), (x - r * 0.28, y - r * 0.28)])


def _face(c, P, k, base, rim, edge=(40, 24, 10)):
    """그라데이션 얼굴 원 (바깥→안쪽으로 밝아짐) + 하이라이트"""
    for j in range(10):
        pygame.draw.circle(c, _lerpc(rim, base, j / 9.0), P(0, 0), int((44 - j * 1.5) * k))
    pygame.draw.circle(c, edge, P(0, 0), int(46 * k), max(3, int(4 * k)))
    pygame.draw.ellipse(c, _lerpc(base, (255, 255, 255), 0.55), pygame.Rect(*P(-27, -37), int(28 * k), int(12 * k)))


_PIC = {}


def draw_pin_icon(surf, i, cx, cy, s, t=None):
    """핀 아이콘 (그림 결과를 1/15초 단위로 캐시 → 매 프레임 벡터 그리기·회전·축소를 안 함)."""
    if t is None:
        t = time.time()
    q = int(t * 15)
    k = (i, int(s), q)
    out = _PIC.get(k)
    if out is None:
        if len(_PIC) > 160:
            _PIC.clear()
        out = _draw_pin_icon_raw(None, i, 0, 0, s, q / 15.0)
        _PIC[k] = out
    if out is not None:
        surf.blit(out, out.get_rect(center=(cx, cy)))


def _draw_pin_icon_raw(surf, i, cx, cy, s, t=None):
    """4배 아니라 2배 확대해서 그린 뒤 줄여 계단 현상 없이 부드럽게. t = 애니메이션 시간(초)"""
    if t is None:
        t = time.time()
    S2 = max(8, int(s * 2))
    c = pygame.Surface((S2, S2), pygame.SRCALPHA)
    k = S2 / 112.0
    mid = S2 // 2
    P = lambda dx, dy: (int(mid + dx * k), int(mid + dy * k))
    ang = 0.0
    sc = 1.0
    ink = (48, 30, 14)
    if i >= 23:
        _draw_tier_pin(c, i - 23, k, mid, t)
    elif 7 <= i <= 22:
        _draw_extra_pin(c, i, k, mid, P, t)
    elif i in (0, 1):
        gold = (255, 206, 70) if i == 0 else (255, 150, 100)
        hi = (255, 240, 160) if i == 0 else (255, 205, 170)
        sh = (214, 150, 30) if i == 0 else (205, 95, 60)
        # 소매, 주먹, 엄지
        cuff = pygame.Rect(*P(-46, 8), int(22 * k), int(44 * k))
        pygame.draw.rect(c, (70, 110, 235), cuff, border_radius=int(6 * k))
        pygame.draw.rect(c, (30, 50, 130), cuff, max(3, int(4 * k)), border_radius=int(6 * k))
        fist = pygame.Rect(*P(-26, -4), int(66 * k), int(54 * k))
        thumb = pygame.Rect(*P(-22, -44), int(24 * k), int(52 * k))
        for rc, rad in ((thumb, int(12 * k)), (fist, int(14 * k))):
            pygame.draw.rect(c, ink, rc.inflate(int(8 * k), int(8 * k)), border_radius=rad + 3)
        for rc, rad in ((thumb, int(12 * k)), (fist, int(14 * k))):
            pygame.draw.rect(c, gold, rc, border_radius=rad)
        pygame.draw.rect(c, sh, pygame.Rect(fist.x, fist.y + int(34 * k), fist.w, int(20 * k)), border_bottom_left_radius=int(14 * k), border_bottom_right_radius=int(14 * k))
        pygame.draw.rect(c, hi, pygame.Rect(thumb.x + int(4 * k), thumb.y + int(5 * k), int(7 * k), int(26 * k)), border_radius=int(4 * k))
        for j in range(3):
            yy = fist.y + int((14 + j * 14) * k)
            pygame.draw.line(c, ink, (fist.x + int(30 * k), yy), (fist.right - int(7 * k), yy), max(2, int(3 * k)))
        if i == 1:
            c = pygame.transform.flip(c, False, True)
        ang = 9 * math.sin(t * 8.0)
        for q in range(3):
            ph = (t * 1.6 + q * 0.33) % 1.0
            _sparkle(c, int(mid + (28 + q * 6) * k * (1 if q % 2 else -1) * 0.9), int(mid + (-34 + q * 12) * k * (1 if i == 0 else -1)),
                     int(max(1, (1 - ph) * 9 * k)), (255, 255, 255, int(230 * (1 - ph))))
    elif i == 2:
        beat = 1.0 + 0.13 * max(0.0, math.sin(t * 9.0)) ** 2
        r = 46 * k * beat
        pygame.draw.polygon(c, (110, 14, 50), _heart_pts(mid, mid + 2 * k, r * 1.13))
        pygame.draw.polygon(c, (235, 40, 90), _heart_pts(mid, mid + 2 * k, r * 1.02))
        pygame.draw.polygon(c, (255, 92, 130), _heart_pts(mid, mid - 1 * k, r * 0.84))
        pygame.draw.polygon(c, (255, 150, 175), _heart_pts(mid - 3 * k, mid - 5 * k, r * 0.5))
        pygame.draw.ellipse(c, (255, 255, 255, 235), pygame.Rect(*P(-30, -26), int(15 * k), int(9 * k)))
        for q in range(3):                                         # 위로 떠오르는 작은 하트
            ph = (t * 0.9 + q * 0.34) % 1.0
            hx = mid + (-32 + q * 32) * k
            hy = mid + (30 - ph * 78) * k
            pygame.draw.polygon(c, (255, 120, 160, int(255 * (1 - ph))), _heart_pts(hx, hy, (8 + 4 * (q % 2)) * k * (1 - ph * 0.4)))
    elif i in (3, 4, 5):
        if i == 3:
            ang = 7 * math.sin(t * 22.0)
            _face(c, P, k, (255, 224, 90), (238, 160, 30))
            for sx in (-1, 1):
                pygame.draw.arc(c, ink, pygame.Rect(*P(sx * 17 - 11, -22), int(22 * k), int(20 * k)), 0.2, math.pi - 0.2, max(3, int(5 * k)))
                pygame.draw.circle(c, (255, 150, 135), P(sx * 30, 8), int(7 * k))
            pygame.draw.ellipse(c, (90, 20, 30), pygame.Rect(*P(-23, 0), int(46 * k), int(34 * k)))
            pygame.draw.rect(c, (255, 255, 255), pygame.Rect(*P(-19, 1), int(38 * k), int(10 * k)), border_radius=int(4 * k))
            pygame.draw.ellipse(c, (255, 110, 130), pygame.Rect(*P(-12, 18), int(24 * k), int(14 * k)))
            pygame.draw.ellipse(c, ink, pygame.Rect(*P(-23, 0), int(46 * k), int(34 * k)), max(3, int(4 * k)))
            for sx in (-1, 1):                                    # 웃다가 튀는 눈물
                ph = (t * 2.4 + (0 if sx < 0 else 0.5)) % 1.0
                pygame.draw.circle(c, (110, 190, 255, int(255 * (1 - ph))), P(sx * 40 + sx * ph * 10, -10 + ph * 8), int(6 * k))
        elif i == 4:
            _face(c, P, k, (150, 200, 255), (70, 120, 220), (20, 40, 100))
            for sx in (-1, 1):
                pygame.draw.ellipse(c, (255, 255, 255), pygame.Rect(*P(sx * 17 - 11, -22), int(22 * k), int(26 * k)))
                pygame.draw.circle(c, (30, 60, 150), P(sx * 17, -8), int(7 * k))
                pygame.draw.circle(c, (255, 255, 255), P(sx * 17 + 2, -11), int(3 * k))
                pygame.draw.ellipse(c, (20, 40, 100), pygame.Rect(*P(sx * 17 - 11, -22), int(22 * k), int(26 * k)), max(2, int(3 * k)))
                for q in range(2):                                # 줄줄 흐르는 눈물
                    ph = (t * 1.5 + q * 0.5 + (0.25 if sx > 0 else 0)) % 1.0
                    ty = -2 + ph * 46
                    pygame.draw.ellipse(c, (60, 140, 255, int(255 * (1 - ph * 0.6))), pygame.Rect(*P(sx * 17 - 4, ty), int(8 * k), int(13 * k)))
            pygame.draw.arc(c, (20, 40, 100), pygame.Rect(*P(-14, 14 + 2 * math.sin(t * 9)), int(28 * k), int(20 * k)), 0.5, math.pi - 0.5, max(3, int(4 * k)))
        else:
            ang = 5 * math.sin(t * 26.0)
            _face(c, P, k, (255, 110, 90), (200, 30, 40), (70, 8, 14))
            for sx in (-1, 1):
                pygame.draw.line(c, (60, 6, 10), P(sx * 32, -24), P(sx * 6, -9), max(4, int(7 * k)))
                pygame.draw.circle(c, (255, 255, 255), P(sx * 16, -2), int(8 * k))
                pygame.draw.circle(c, (60, 6, 10), P(sx * 15, -1), int(4 * k))
            pygame.draw.rect(c, (255, 255, 255), pygame.Rect(*P(-18, 14), int(36 * k), int(14 * k)), border_radius=int(4 * k))
            pygame.draw.rect(c, (60, 6, 10), pygame.Rect(*P(-18, 14), int(36 * k), int(14 * k)), max(2, int(3 * k)), border_radius=int(4 * k))
            for q in range(1, 4):
                pygame.draw.line(c, (60, 6, 10), P(-18 + q * 9, 14), P(-18 + q * 9, 28), max(2, int(2 * k)))
            pul = 1.0 + 0.25 * math.sin(t * 12)                    # 💢 혈관 마크
            for a0 in (0, 90, 180, 270):
                ar = math.radians(a0 + 45)
                pygame.draw.arc(c, (255, 40, 50), pygame.Rect(*P(10, -52), int(26 * k * pul), int(26 * k * pul)), ar, ar + 1.1, max(3, int(5 * k)))
            for q in range(2):                                    # 머리 위 김
                ph = (t * 1.3 + q * 0.5) % 1.0
                pygame.draw.circle(c, (255, 255, 255, int(200 * (1 - ph))), P(-18 + q * 30, -36 - ph * 14), int((6 + ph * 7) * k))
    else:
        pul = 1.0 + 0.06 * math.sin(t * 7.0)
        sc = pul
        rb = pygame.Rect(*P(-50, -26), int(100 * k), int(52 * k))
        pygame.draw.rect(c, (16, 40, 110), rb.inflate(int(8 * k), int(8 * k)), border_radius=int(16 * k))
        for j in range(8):
            pygame.draw.rect(c, _lerpc((60, 130, 245), (30, 80, 200), j / 7.0), pygame.Rect(rb.x, rb.y + j * rb.h // 8, rb.w, rb.h // 8 + 1))
        m = pygame.Surface(rb.size, pygame.SRCALPHA)
        pygame.draw.rect(m, (255, 255, 255, 255), m.get_rect(), border_radius=int(14 * k))
        c2 = pygame.Surface(rb.size, pygame.SRCALPHA)
        c2.blit(c, (0, 0), rb)
        c2.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        sx = int(((t * 1.1) % 1.6 - 0.3) * rb.w)                  # 지나가는 빛줄기
        pygame.draw.polygon(c2, (255, 255, 255, 130), [(sx, 0), (sx + int(18 * k), 0), (sx - int(6 * k), rb.h), (sx - int(24 * k), rb.h)])
        c2.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        c.blit(c2, rb.topleft)
        pygame.draw.rect(c, (120, 180, 255), pygame.Rect(rb.x + int(8 * k), rb.y + int(5 * k), rb.w - int(16 * k), int(8 * k)), border_radius=int(4 * k))
        f = _pin_font(max(14, int(46 * k)))
        tt = f.render("GG", True, (255, 255, 255))
        oo = f.render("GG", True, (12, 30, 90))
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (3, 3), (-3, 3)):
            c.blit(oo, oo.get_rect(center=(mid + dx, mid + dy)))
        c.blit(tt, tt.get_rect(center=(mid, mid)))
        for q in range(2):
            ph = (t * 1.4 + q * 0.5) % 1.0
            _sparkle(c, int(mid + (-38 + q * 76) * k), int(mid + (-30 + q * 8) * k), int(max(1, (1 - ph) * 11 * k)), (255, 245, 170, int(255 * (1 - ph))))
    if abs(ang) > 0.01 or abs(sc - 1.0) > 0.001:
        c = pygame.transform.rotozoom(c, ang, sc)
    out = pygame.transform.smoothscale(c, (max(1, int(c.get_width() / 2)), max(1, int(c.get_height() / 2))))
    if surf is None:
        return out
    surf.blit(out, out.get_rect(center=(cx, cy)))


# ---- 추가 핀 (7~22) + 티어 핀 (23~) ----
_EX = {
    7: ((255, 214, 80), (255, 150, 40), "happy", "open", ()),
    8: ((255, 214, 80), (255, 150, 40), "wink", "tongue", ("sparkle",)),
    9: ((190, 220, 255), (90, 130, 220), "x", "o", ("sweat",)),
    10: ((255, 214, 80), (255, 150, 40), "shades", "smile", ()),
    11: ((170, 200, 255), (90, 110, 210), "sleep", "flat", ("zzz",)),
    12: ((255, 170, 190), (235, 80, 120), "heart", "smile", ("hearts",)),
    13: ((255, 226, 120), (255, 160, 50), "big", "o", ("sweat",)),
    14: ((255, 110, 90), (190, 30, 30), "angry", "teeth", ("steam",)),
    15: ((170, 215, 255), (70, 130, 230), "cry", "frown", ()),
    16: ((255, 214, 80), (255, 150, 40), "smirk", "smirk", ("blush",)),
    17: ((255, 226, 120), (255, 160, 50), "star", "open", ("sparkle",)),
    18: ((240, 240, 235), (170, 170, 175), "x", "teeth", ()),
    19: ((255, 214, 80), (255, 150, 40), "happy", "smile", ("crown",)),
    20: ((255, 150, 60), (220, 50, 20), "angry", "open", ("fire",)),
}


def _draw_extra_pin(c, i, k, mid, P, t):
    if i in (21, 22):
        txt = "ㅇㅈ" if i == 21 else "ㄱㄱ"
        col = (255, 120, 150) if i == 21 else (110, 230, 160)
        rb = pygame.Rect(*P(-50, -28), int(100 * k), int(56 * k))
        pygame.draw.rect(c, (24, 20, 40), rb.inflate(int(8 * k), int(8 * k)), border_radius=int(18 * k))
        pygame.draw.rect(c, col, rb, border_radius=int(16 * k))
        pygame.draw.rect(c, _lerpc(col, (255, 255, 255), 0.6), pygame.Rect(rb.x + int(8 * k), rb.y + int(5 * k), rb.w - int(16 * k), int(9 * k)), border_radius=int(4 * k))
        f = _pin_font(max(14, int(44 * k)))
        tt = f.render(txt, True, (255, 255, 255)); oo = f.render(txt, True, (40, 20, 40))
        bob = int(3 * k * math.sin(t * 6))
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            c.blit(oo, oo.get_rect(center=(mid + dx, mid + dy + bob)))
        c.blit(tt, tt.get_rect(center=(mid, mid + bob)))
        return
    base, rim, eyes, mouth, ex = _EX[i]
    bob = int(3 * k * math.sin(t * 5))
    _face(c, lambda dx, dy: P(dx, dy + bob * 0), k, base, rim)
    lw = max(3, int(5 * k))
    ink = (48, 30, 14)
    E = lambda dx, dy: P(dx, dy - 6)
    if eyes == "happy":
        for sx in (-17, 17):
            pygame.draw.arc(c, ink, pygame.Rect(*E(sx - 9, -8), int(18 * k), int(18 * k)), 0.3, math.pi - 0.3, lw)
    elif eyes == "wink":
        pygame.draw.circle(c, ink, E(-17, 0), int(6 * k))
        pygame.draw.arc(c, ink, pygame.Rect(*E(8, -8), int(18 * k), int(18 * k)), 0.3, math.pi - 0.3, lw)
    elif eyes == "x":
        for sx in (-17, 17):
            a, b = E(sx - 7, -7), E(sx + 7, 7)
            pygame.draw.line(c, ink, a, b, lw); pygame.draw.line(c, ink, (a[0], b[1]), (b[0], a[1]), lw)
    elif eyes == "shades":
        pygame.draw.rect(c, (20, 20, 30), pygame.Rect(*E(-33, -8), int(30 * k), int(18 * k)), border_radius=int(6 * k))
        pygame.draw.rect(c, (20, 20, 30), pygame.Rect(*E(3, -8), int(30 * k), int(18 * k)), border_radius=int(6 * k))
        pygame.draw.line(c, (20, 20, 30), E(-4, -2), E(4, -2), lw)
        pygame.draw.line(c, (120, 140, 190), E(-29, -4), E(-20, -4), max(2, int(3 * k)))
    elif eyes == "sleep":
        for sx in (-17, 17):
            pygame.draw.arc(c, ink, pygame.Rect(*E(sx - 9, -4), int(18 * k), int(14 * k)), math.pi + 0.3, 2 * math.pi - 0.3, lw)
    elif eyes == "heart":
        for sx in (-17, 17):
            x, y = E(sx, 0)
            pygame.draw.circle(c, (230, 40, 80), (x - int(4 * k), y - int(2 * k)), int(6 * k))
            pygame.draw.circle(c, (230, 40, 80), (x + int(4 * k), y - int(2 * k)), int(6 * k))
            pygame.draw.polygon(c, (230, 40, 80), [(x - int(10 * k), y), (x + int(10 * k), y), (x, y + int(12 * k))])
    elif eyes == "big":
        for sx in (-17, 17):
            pygame.draw.circle(c, (255, 255, 255), E(sx, 0), int(11 * k)); pygame.draw.circle(c, ink, E(sx, 0), int(11 * k), max(2, int(3 * k)))
            pygame.draw.circle(c, ink, E(sx, 1), int(4 * k))
    elif eyes == "angry":
        for sx, sg in ((-17, 1), (17, -1)):
            pygame.draw.circle(c, ink, E(sx, 4), int(5.5 * k))
            pygame.draw.line(c, ink, E(sx - 11 * sg, -12), E(sx + 11 * sg, -4), lw + 1)
    elif eyes == "cry":
        for sx in (-17, 17):
            pygame.draw.circle(c, ink, E(sx, 0), int(5.5 * k))
            ph = (t * 1.6 + (0.3 if sx > 0 else 0)) % 1.0
            pygame.draw.ellipse(c, (110, 190, 255), pygame.Rect(*E(sx - 4, 6 + ph * 22), int(8 * k), int(12 * k)))
    elif eyes == "smirk":
        pygame.draw.circle(c, ink, E(-17, 0), int(5.5 * k)); pygame.draw.circle(c, ink, E(17, 0), int(5.5 * k))
        pygame.draw.line(c, ink, E(-27, -11), E(-8, -8), lw); pygame.draw.line(c, ink, E(8, -12), E(27, -6), lw)
    elif eyes == "star":
        for sx in (-17, 17):
            x, y = E(sx, 0)
            pygame.draw.polygon(c, (255, 80, 60), _rt0._star_pts(x, y, int(12 * k), int(5 * k), t * 2, 5))
    M = lambda dx, dy: P(dx, dy + 14)
    if mouth == "smile":
        pygame.draw.arc(c, ink, pygame.Rect(*M(-17, -14), int(34 * k), int(28 * k)), math.pi + 0.5, 2 * math.pi - 0.5, lw)
    elif mouth == "open":
        pygame.draw.ellipse(c, (120, 30, 40), pygame.Rect(*M(-15, -6), int(30 * k), int(24 * k)))
        pygame.draw.ellipse(c, (255, 120, 130), pygame.Rect(*M(-8, 6), int(16 * k), int(9 * k)))
    elif mouth == "tongue":
        pygame.draw.arc(c, ink, pygame.Rect(*M(-17, -14), int(34 * k), int(28 * k)), math.pi + 0.5, 2 * math.pi - 0.5, lw)
        pygame.draw.ellipse(c, (255, 110, 130), pygame.Rect(*M(-6, 4), int(14 * k), int(16 * k)))
    elif mouth == "o":
        pygame.draw.ellipse(c, (110, 30, 40), pygame.Rect(*M(-8, -4), int(16 * k), int(20 * k)))
    elif mouth == "flat":
        pygame.draw.line(c, ink, M(-11, 4), M(11, 4), lw)
    elif mouth == "frown":
        pygame.draw.arc(c, ink, pygame.Rect(*M(-14, 2), int(28 * k), int(22 * k)), 0.5, math.pi - 0.5, lw)
    elif mouth == "teeth":
        rr = pygame.Rect(*M(-17, -2), int(34 * k), int(18 * k))
        pygame.draw.rect(c, (255, 255, 255), rr, border_radius=int(5 * k)); pygame.draw.rect(c, ink, rr, max(2, int(3 * k)), border_radius=int(5 * k))
        pygame.draw.line(c, ink, (rr.centerx, rr.y), (rr.centerx, rr.bottom), max(2, int(2 * k)))
    elif mouth == "smirk":
        pygame.draw.arc(c, ink, pygame.Rect(*M(-6, -12), int(28 * k), int(24 * k)), math.pi + 0.7, 2 * math.pi - 0.2, lw)
    for e in ex:
        if e == "blush":
            for sx in (-28, 28):
                s2 = pygame.Surface((int(22 * k), int(12 * k)), pygame.SRCALPHA); pygame.draw.ellipse(s2, (255, 90, 110, 150), s2.get_rect())
                c.blit(s2, P(sx - 11, 6))
        elif e == "sweat":
            ph = (t * 1.2) % 1.0
            pygame.draw.ellipse(c, (120, 200, 255), pygame.Rect(*P(30, -30 + ph * 14), int(10 * k), int(15 * k)))
        elif e == "zzz":
            f = _pin_font(max(12, int(26 * k)))
            for q in range(2):
                ph = (t * 0.9 + q * 0.5) % 1.0
                z = f.render("z", True, (60, 80, 180)); z.set_alpha(int(255 * (1 - ph)))
                c.blit(z, P(24 + q * 10 + ph * 6, -30 - ph * 22 - q * 8))
        elif e == "hearts":
            for q in range(2):
                ph = (t * 1.0 + q * 0.5) % 1.0
                x, y = P(-30 + q * 60, -34 - ph * 16)
                pygame.draw.circle(c, (255, 70, 110, int(255 * (1 - ph))), (x - int(3 * k), y), int(5 * k)); pygame.draw.circle(c, (255, 70, 110), (x + int(3 * k), y), int(5 * k))
                pygame.draw.polygon(c, (255, 70, 110), [(x - int(8 * k), y + int(1 * k)), (x + int(8 * k), y + int(1 * k)), (x, y + int(10 * k))])
        elif e == "sparkle":
            for q in range(2):
                ph = (t * 1.4 + q * 0.5) % 1.0
                _sparkle(c, int(mid + (-38 + q * 76) * k), int(mid + (-30 + q * 8) * k), int(max(1, (1 - ph) * 11 * k)), (255, 245, 170, int(255 * (1 - ph))))
        elif e == "steam":
            for q in range(2):
                ph = (t * 1.3 + q * 0.5) % 1.0
                pygame.draw.circle(c, (255, 255, 255, int(200 * (1 - ph))), P(-18 + q * 30, -42 - ph * 14), int((6 + ph * 7) * k))
        elif e == "crown":
            pts = [P(-26, -36), P(-30, -62), P(-14, -48), P(0, -68), P(14, -48), P(30, -62), P(26, -36)]
            pygame.draw.polygon(c, (255, 200, 40), pts); pygame.draw.polygon(c, (150, 100, 10), pts, max(2, int(3 * k)))
            pygame.draw.circle(c, (230, 50, 70), P(0, -50), int(4 * k))
        elif e == "fire":
            for q in range(5):
                ph = (t * 2.2 + q * 0.2) % 1.0
                x, y = P(-34 + q * 17, -40 - ph * 20)
                pygame.draw.polygon(c, (255, 190 - q * 10, 40, int(255 * (1 - ph))), [(x - int(8 * k), y + int(14 * k)), (x, y - int(14 * k * (1.2 - ph * 0.5))), (x + int(8 * k), y + int(14 * k))])


def _draw_tier_pin(c, ti, k, mid, t):
    import rating as _rt
    pygame.draw.circle(c, (20, 24, 56, 235), (mid, mid), int(50 * k))
    pygame.draw.circle(c, _rt.tier_color(ti, t), (mid, mid), int(50 * k), max(3, int(5 * k)))
    _rt.draw_emblem(c, mid, mid - int(4 * k), int((30 + ti * 0.5) * k), ti, t)


_PIN_COLS, _PIN_ROWS = 7, 1


def _owned_pins():
    try:
        import rating as _rt
        return _rt.pin_slots()[0]
    except Exception:
        return list(range(_N_BASE))


def _pin_pages(owned):
    per = _PIN_COLS * _PIN_ROWS
    return max(1, (len(owned) + per - 1) // per)


def _pin_rects(W):
    """현재 페이지의 (핀id, rect) 목록"""
    owned = _owned_pins()
    per = _PIN_COLS * _PIN_ROWS
    pg = max(0, min(_pin_pages(owned) - 1, _PIN_UI.get("page", 0)))
    _PIN_UI["page"] = pg
    sz, gap = 104, 10
    x1 = W - 270
    out = []
    for n, pid in enumerate(owned[pg * per:(pg + 1) * per]):
        c, r = n % _PIN_COLS, n // _PIN_COLS
        out.append((pid, pygame.Rect(x1 - (_PIN_COLS - c) * (sz + gap) + gap, 120 + r * (sz + gap), sz, sz)))
    return out


def _pin_nav(W):
    sz, gap = 92, 8
    y = 120 + _PIN_ROWS * (sz + gap)
    x1 = W - 270
    right = x1 + gap
    return pygame.Rect(right - 3 * 60, y, 60, 50), pygame.Rect(right - 60, y, 60, 50)


def _pin_btn_rect(W):
    return pygame.Rect(W - 250, 120, 104, 104)


def pin_handle(sess, ev, W):
    """True면 이 이벤트는 핀이 먹음"""
    if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
        if _PIN_UI["open"]:
            for i, r in _pin_rects(W):
                if r.collidepoint(ev.pos):
                    sess.send_pin(i)
                    _PIN_UI["open"] = False
                    return True
            pv, nx = _pin_nav(W)
            npg = _pin_pages(_owned_pins())
            if pv.collidepoint(ev.pos):
                _PIN_UI["page"] = (_PIN_UI.get("page", 0) - 1) % npg
                return True
            if nx.collidepoint(ev.pos):
                _PIN_UI["page"] = (_PIN_UI.get("page", 0) + 1) % npg
                return True
        if _pin_btn_rect(W).inflate(20, 20).collidepoint(ev.pos):
            _PIN_UI["open"] = not _PIN_UI["open"]
            return True
        if _PIN_UI["open"]:
            _PIN_UI["open"] = False
    return False


def _spring(a):
    if a <= 0:
        return 0.0
    return 1 - math.exp(-7.0 * a) * math.cos(16.0 * a)


def _draw_bubble(screen, i, x, y, age, scale):
    pop = _spring(min(age, 0.8))
    leave = max(0.0, (age - 2.1) / 0.45)
    fade = 1.0 - leave
    sz = int(150 * scale * max(0.0, pop))
    if sz < 20 or fade <= 0:
        return
    bw = sz
    bob = 3.5 * math.sin(age * 5.5)
    rise = leave * 26
    W2, H2 = bw + 40, bw + 66
    surf = pygame.Surface((W2, H2), pygame.SRCALPHA)
    r = pygame.Rect(20, 14, bw, bw)
    rad = bw // 3
    pygame.draw.rect(surf, (0, 0, 0, 80), r.move(0, 7), border_radius=rad)                      # 그림자
    pygame.draw.rect(surf, (28, 34, 80), r.inflate(8, 8), border_radius=rad + 3)               # 바깥 테두리
    pygame.draw.rect(surf, (246, 249, 255), r, border_radius=rad)
    pygame.draw.rect(surf, (200, 214, 245), pygame.Rect(r.x + 4, r.bottom - bw // 5, r.w - 8, bw // 5 - 3),
                     border_bottom_left_radius=rad - 3, border_bottom_right_radius=rad - 3)
    tail = [(r.centerx - 15, r.bottom - 2), (r.centerx + 15, r.bottom - 2), (r.centerx + 3, r.bottom + 28)]
    pygame.draw.polygon(surf, (28, 34, 80), [(tail[0][0] - 3, tail[0][1] - 3), (tail[1][0] + 3, tail[1][1] - 3), (tail[2][0], tail[2][1] + 4)])
    pygame.draw.polygon(surf, (246, 249, 255), tail)
    draw_pin_icon(surf, i, r.centerx, r.centery, int(bw * 0.8), t=age)
    ang = 4.5 * math.sin(age * 6.0) * (1 - min(1.0, age / 1.6)) + (-8 * leave)
    if abs(ang) > 0.1:
        surf = pygame.transform.rotozoom(surf, ang, 1.0)
    if fade < 1:
        surf.set_alpha(int(255 * fade))
    if age < 0.4:                                                                              # 등장 충격 링
        ra = int(40 + age * 220)
        ring = pygame.Surface((ra * 2 + 8, ra * 2 + 8), pygame.SRCALPHA)
        pygame.draw.circle(ring, (255, 255, 255, int(200 * (1 - age / 0.4))), (ra + 4, ra + 4), ra, 5)
        screen.blit(ring, (int(x - ra - 4), int(y - bw // 2 - 10 - ra)))
    screen.blit(surf, (int(x - surf.get_width() / 2), int(y - bw - 34 + bob - rise)))


def draw_pins(sess, world, screen):
    now = time.time()
    sess.pins = [p for p in sess.pins if now - p[2] < 2.7]
    for pid, i, ts in sess.pins:
        ctrl = _pctl(pid)
        for p in getattr(world, "players", []):
            if getattr(p, "control", None) == ctrl and getattr(p, "alive", False):
                sx, sy, z = _w2s(world, p.pos.x, p.pos.y)
                rr = getattr(p, "radius", 20) * z
                _draw_bubble(screen, i, sx, sy - rr - 14, now - ts, 0.9 if z > 1 else 0.7)
                break


def _ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


_PIN_UI.setdefault("t", 0.0)


def draw_pin_ui(sess, screen):
    W = screen.get_width()
    now = time.time()
    b = _pin_btn_rect(W)
    cd = sess.pin_cooldown()
    # 열림/닫힘 애니메이션 진행도
    tgt = 1.0 if _PIN_UI["open"] else 0.0
    _PIN_UI["t"] += (tgt - _PIN_UI["t"]) * 0.32
    k = _PIN_UI["t"]
    pulse = 1.0 + (0.06 * math.sin(now * 3.0) if cd <= 0 and not _PIN_UI["open"] else 0.0)
    R_ = int(52 * pulse)
    s = pygame.Surface(b.size, pygame.SRCALPHA)
    pygame.draw.circle(s, (20, 26, 60, 215), (52, 52), R_)
    ring = (255, 220, 120, 255) if _PIN_UI["open"] else ((120, 130, 160, 255) if cd > 0 else (150, 190, 255, 255))
    pygame.draw.circle(s, ring, (52, 52), R_, 4)
    if cd > 0:       # 쿨타임: 시계방향으로 차오르는 호 + 남은 초
        frac = 1.0 - cd / sess.PIN_CD
        rect = pygame.Rect(52 - R_ + 2, 52 - R_ + 2, 2 * R_ - 4, 2 * R_ - 4)
        pygame.draw.arc(s, (255, 200, 90, 255), rect, math.pi / 2, math.pi / 2 + 2 * math.pi * frac, 6)
    screen.blit(s, b.move(0, 0))
    draw_pin_icon(screen, 0, b.centerx, b.centery, 60 if cd <= 0 else 48)
    if cd > 0:
        try:
            f = pygame.font.SysFont("malgungothic", 30, bold=True)
            t = f.render("%.1f" % cd, True, (255, 230, 150))
            screen.blit(t, (b.centerx - t.get_width() // 2, b.bottom - 4))
        except Exception:
            pass
    if k > 0.03:
        rs = _pin_rects(W)
        n = len(rs)
        for q_, (pid_, r) in enumerate(rs):
            i = pid_
            kk = _ease(k * 1.6 - (n - 1 - q_) * 0.03)       # 버튼 쪽부터 차례로 펼쳐짐
            if kk <= 0.01:
                continue
            sz = int(r.w * (0.6 + 0.4 * kk))
            rr = pygame.Rect(0, 0, sz, sz)
            rr.center = (r.centerx + int((1 - kk) * r.w * 2), r.centery)
            s = pygame.Surface(rr.size, pygame.SRCALPHA)
            ok = cd <= 0
            pygame.draw.rect(s, (20, 26, 60, int(230 * kk)) if ok else (30, 32, 50, int(200 * kk)), s.get_rect(), border_radius=22)
            pygame.draw.rect(s, (150, 190, 255, int(255 * kk)) if ok else (90, 95, 120, int(255 * kk)), s.get_rect(), 3, border_radius=22)
            screen.blit(s, rr)
            draw_pin_icon(screen, i, rr.centerx, rr.centery, int(68 * (0.6 + 0.4 * kk)) if ok else 52)
        pv, nx = _pin_nav(W)
        npg = _pin_pages(_owned_pins())
        if npg > 1:
            for rc, ch in ((pv, "◀"), (nx, "▶")):
                pygame.draw.rect(screen, (20, 26, 60), rc, border_radius=14)
                pygame.draw.rect(screen, (150, 190, 255), rc, 3, border_radius=14)
                try:
                    f = pygame.font.SysFont("malgungothic", 28, bold=True)
                    tx = f.render(ch, True, (220, 230, 255))
                    screen.blit(tx, tx.get_rect(center=rc.center))
                except Exception:
                    pass
            try:
                f = pygame.font.SysFont("malgungothic", 24, bold=True)
                tx = f.render("%d/%d" % (_PIN_UI.get("page", 0) + 1, npg), True, (220, 230, 255))
                screen.blit(tx, tx.get_rect(center=((pv.right + nx.x) // 2, pv.centery)))
            except Exception:
                pass


def _ping_color(ms):
    if ms < 70:
        return (90, 235, 130)
    if ms < 130:
        return (255, 215, 90)
    return (255, 100, 100)


def _pill(screen, rect, col_bg, col_bd, alpha=190):
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(s, (*col_bg, alpha), s.get_rect(), border_radius=rect.h // 2)
    pygame.draw.rect(s, (*col_bd, 255), s.get_rect(), 2, border_radius=rect.h // 2)
    screen.blit(s, rect.topleft)


def _txt_out(screen, f, text, col, pos, center=False):
    t = f.render(text, True, col)
    sh = f.render(text, True, (0, 0, 0))
    x, y = pos
    if center:
        x -= t.get_width() // 2
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2)):
        screen.blit(sh, (x + dx, y + dy))
    screen.blit(t, (x, y))
    return t.get_width()


def draw_hud(sess, world, screen, font, stalled):
    W, H = screen.get_size()
    now = time.time()
    me = None
    try:
        me = _my_fighter(sess, world)
        if me is not None:
            col = (90, 170, 255) if me.team == 0 else ((255, 110, 110) if me.team == 1 else (120, 230, 120))
            _sx, _sy, _z = _w2s(world, me.pos.x, me.pos.y)
            x, y = int(_sx), int(_sy)
            r = int(getattr(me, "radius", 20) * _z)
            # 내 캐릭터 표시: 숨쉬는 링 + 위아래로 둥실거리는 화살표
            br = int(3 * math.sin(now * 4.0))
            pygame.draw.circle(screen, col, (x, y), r + 10 + br, 4)
            ty = y - r - 40 + int(4 * math.sin(now * 5.0))
            pts = [(x - 15, ty - 16), (x + 15, ty - 16), (x, ty + 8)]
            pygame.draw.polygon(screen, col, pts)
            pygame.draw.polygon(screen, (0, 0, 0), pts, 2)
            lab = font.render("나 (P%d)" % ((sess.pid or 0) + 1), True, (255, 255, 255))
            pr = pygame.Rect(0, 0, lab.get_width() + 24, lab.get_height() + 8)
            pr.midbottom = (x, ty - 18)
            _pill(screen, pr, (10, 14, 34), col, 200)
            screen.blit(lab, (pr.x + 12, pr.y + 4))
    except Exception:
        pass
    _h = sorted(x for v in sess.rtt_hist.values() for x in v[-9:])
    if _h:
        ms = int(_h[len(_h) // 2])
    else:
        ms = int(sess.rtt) if sess.rtt is not None else None
    try:
        f = pygame.font.SysFont("malgungothic", 30, bold=True)
        fs = pygame.font.SysFont("malgungothic", 24, bold=False)
    except Exception:
        f = fs = font
    # ── 상단 상태 알약: 핑 신호등 + 핑/지연/경로 ──
    pn = getattr(sess.tr, "path_name", None)
    path = pn() if pn else ""
    ping_t = ("%dms" % ms) if ms is not None else "--"
    delay_t = "%dms" % int(sess.D * 1000 / TICK_HZ)
    who = "P%d %s" % ((sess.pid or 0) + 1, "방장" if sess.host else "참가자")
    parts = [(who, (255, 255, 255)), ("핑 " + ping_t, _ping_color(ms) if ms is not None else (200, 200, 200)),
             ("지연 " + delay_t, (190, 210, 255)), (path, (150, 255, 200) if "P2P" in path else (255, 210, 140))]
    ws = [fs.size(p[0])[0] for p in parts if p[0]]
    tw = sum(ws) + 34 * len(ws) + 50
    pill = pygame.Rect(14, 8, tw, 44)       # 좌상단 (중앙 상단은 게임 타이머/점수)
    _pill(screen, pill, (8, 12, 30), (90, 110, 190), 195)
    dot = _ping_color(ms) if ms is not None else (160, 160, 160)
    pr_ = 8 + int(2 * (0.5 + 0.5 * math.sin(now * 5.0)))
    pygame.draw.circle(screen, dot, (pill.x + 26, pill.centery), pr_)
    x = pill.x + 48
    for txt, c in parts:
        if not txt:
            continue
        screen.blit(fs.render(txt, True, c), (x, pill.centery - fs.get_height() // 2))
        x += fs.size(txt)[0] + 34
    if stalled and sess.stall_since and now - sess.stall_since > 0.35:
        n = int(now * 3) % 4
        _pd = getattr(sess.tr, "p2p_pending", lambda: False)()
        m = ("직접연결 다시 잇는 중" if _pd and now - sess.stall_since > 1.2 else "상대 입력 기다리는 중") + "." * n
        wv = f.size(m)[0] + 60
        r2 = pygame.Rect(0, 72, wv, 46)
        r2.centerx = W // 2
        _pill(screen, r2, (60, 40, 10), (255, 200, 90), 215)
        _txt_out(screen, f, m, (255, 225, 140), (r2.x + 30, r2.y + 4))
    if sess.desync_at is not None:
        a = 0.6 + 0.4 * math.sin(now * 6.0)
        m = "⚠ 동기화가 어긋났어요 (t%d 보정%d) · ESC로 나가서 다시 만들어주세요" % (sess.tick, getattr(sess, "fixes", 0))
        wv = f.size(m)[0] + 60
        r3 = pygame.Rect(0, 126, wv, 48)
        r3.centerx = W // 2
        _pill(screen, r3, (70, 12, 16), (255, int(90 + 70 * a), 90), 225)
        _txt_out(screen, f, m, (255, 190, 190), (r3.x + 30, r3.y + 5))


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
                c.connect_async(host, port, keepalive=8)
                c.loop_start()
                self.clients.append(c)
            except Exception:
                pass
        return bool(self.clients)

    def publish(self, code, title, comp, n, nmax):
        import json
        pl = json.dumps({"t": title, "m": comp, "n": n, "x": nmax, "ts": time.time()}, ensure_ascii=False).encode("utf-8")
        self.my_code = code
        MY_CODES.add(code)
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
        self.multi = sess.n >= 3
        self.my_team = (sess.pid or 0) % 2 if self.multi else (0 if sess.host else 1)
        self.reqs = []
        self.rseen = set()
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
            if kind == b"b" and len(body) >= 3 and self.s.host:
                k = (body[0], body[1])
                if k not in self.rseen:
                    self.rseen.add(k)
                    self.reqs.append((body[0] % 2, body[2:].decode("utf-8", "ignore")))
                continue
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
        """False 를 돌려주면 (팀전 참가자) 로컬 적용 안 함 — 방장이 확정해서 다시 보내줌"""
        if self.multi and not self.s.host:
            self.seq = (self.seq + 1) & 255
            pl = bytes([self.s.pid or 0, self.seq]) + arch.encode("utf-8")
            self.s._tx(b"b", pl, True)
            self.s.__dict__.setdefault("resend", []).append((time.time() + 0.3, b"b", pl))
            return False
        self.seq = (self.seq + 1) & 255
        self.s._tx(b"B", bytes([self.seq]) + arch.encode("utf-8"), True)

    def pop_picks(self):
        self._drain()
        out, self.picks = self.picks, []
        return out

    def pop_requests(self):
        """(방장) 팀원들의 픽 요청 (team, arch) — 그 팀 차례에 먼저 온 것만 확정"""
        out, self.reqs = self.reqs, []
        return out

    @staticmethod
    def team_turn(phase, cur, team):
        if phase == 0:
            return team == 0
        if phase == 1:
            return team == 1
        if phase == 3:
            return cur == team
        return False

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


import math
# ======================= 로비 (동적 GUI: 방 목록 / 방 만들기 / 대기실) =======================
import dynui as _dy

TITLE_PRESETS = ["빠르게 한판", "초보 환영", "고수만 오세요", "친선전", "랭크 연습", "심심해서 만듦"]


def _clip(f, text, maxw):
    if f.size(text)[0] <= maxw:
        return text
    while text and f.size(text + "…")[0] > maxw:
        text = text[:-1]
    return text + "…"


def lobby(screen, font, sess_in=None):
    """온라인 방 목록 / 방 만들기 / 대기실. 모두 준비되면 started 된 Session, 취소 시 None.
    sess_in: 판이 끝나고 같은 방으로 돌아온 세션(리겜)."""
    W, H = screen.get_size()
    ui = _dy.DynUI(W, H)
    clk = pygame.time.Clock()
    state = "menu"      # menu | list | join | room | title
    code_in = ""
    sess = sess_in
    joined_at = None
    rdir = None
    last_pub = 0.0
    list_scroll = 0
    title_buf = ""
    chat_buf = ""
    chat_focus = False
    QUICK = ["ㅎㅇ", "ㄱㄱ", "준비!", "ㅋㅋ", "ㅈㅅ"]
    cx = W // 2

    def screen_msg(t):
        ui.background(screen)
        ui.text(screen, t, (cx, H // 2 - 20), 44, (210, 225, 255), center=True)
        pygame.display.flip()
        pygame.event.pump()

    def ensure_dir():
        nonlocal rdir
        if rdir is None:
            rdir = RoomDir()
            rdir.start()

    def go(st):
        nonlocal state
        state = st
        ui.enter()

    def start_host():
        nonlocal sess, last_pub
        screen_msg("방 여는 중…")
        order, res = probe_brokers()
        for bi in order:
            if res.get(bi, 99) >= 99:
                continue
            host, port = BROKERS[bi]
            first = random.choice({0: "0123", 1: "456", 2: "789"}[bi])
            code = first + "".join(random.choice("0123456789") for _ in range(5))
            tr = MqttTransport(host, port, code, HOST_ID)
            screen_msg("방 여는 중… " + host)
            if tr.connect():
                sess = Session(tr, HOST_ID, code, n=2, host=True)
                sess.title = "유준의 방"
                ensure_dir()
                last_pub = 0.0
                go("room")
                return
        ui.toast("인터넷 연결을 확인해 주세요 (방 서버 접속 실패)")

    def start_join(code):
        nonlocal sess, joined_at, code_in
        host, port = BROKERS[broker_index_for_code(code)]
        my_id = "g%08x" % random.getrandbits(32)
        tr = MqttTransport(host, port, code, my_id)
        screen_msg("방에 접속 중… " + host)
        if tr.connect(patient=True):
            sess = Session(tr, my_id, code, n=2, host=False)
            joined_at = time.time()
            code_in = code
            go("room")
            return
        ui.toast("접속 실패 — 인터넷을 확인해 주세요")

    def leave_room():
        nonlocal sess, joined_at
        if sess is not None:
            try:
                sess._tx(b"Q", b"", True)
                time.sleep(0.08)
            except Exception:
                pass
            sess.close(False)
            sess = None
        if rdir is not None and rdir.my_code:
            rdir.clear()
        joined_at = None

    def close_all():
        leave_room()
        if rdir is not None:
            rdir.stop()

    # ---------- 레이아웃 (그리기·터치 공용) ----------
    def layout():
        L = {}
        L["back"] = pygame.Rect(40, 36, 270, 84)
        if state == "menu":
            L["host"] = pygame.Rect(cx - 520, 300, 1040, 150)
            L["list"] = pygame.Rect(cx - 520, 480, 1040, 150)
            L["join"] = pygame.Rect(cx - 520, 660, 1040, 130)
        elif state == "list":
            rooms = rdir.list() if rdir else []
            for i, (code, d) in enumerate(rooms[list_scroll:list_scroll + 6]):
                L["enter:" + code] = pygame.Rect(cx - 700, 230 + i * 118, 1400, 104)
            L["join"] = pygame.Rect(cx - 700, H - 150, 680, 96)
            L["refresh"] = pygame.Rect(cx + 20, H - 150, 680, 96)
        elif state == "join":
            kw, kh, gap = 190, 120, 14
            x0, y0 = cx - (kw * 3 + gap * 2) // 2, 330
            for i, k in enumerate(["1", "2", "3", "4", "5", "6", "7", "8", "9", "⌫", "0", "참가"]):
                r, c = divmod(i, 3)
                L["k" + k] = pygame.Rect(x0 + c * (kw + gap), y0 + r * (kh + gap), kw, kh)
        elif state == "room" and sess is not None:
            if sess.host:
                for _mi in range(len(ROOM_MODES)):
                    L["mode%d" % (_mi + 1)] = pygame.Rect(150 + (_mi % 4) * 200, 480 + (_mi // 4) * 92, 190, 82)
                L["nminus"] = pygame.Rect(150, 580, 90, 72)
                L["nplus"] = pygame.Rect(450, 580, 90, 72)
                L["title"] = pygame.Rect(700, 250, 230, 80)
                if sess.guests:
                    L["kick"] = pygame.Rect(1610, 303, 200, 70)
                L["destroy"] = pygame.Rect(150, 880, 360, 100)
            L["ready"] = pygame.Rect(cx - 380, 860, 760, 140)
            for qi, qt in enumerate(QUICK):
                L["q:" + qt] = pygame.Rect(1030 + qi * 168, 556, 158, 52)
            L["chatbox"] = pygame.Rect(1030, 622, 640, 64)
            L["send"] = pygame.Rect(1684, 622, 156, 64)
        elif state == "title":
            for i, t in enumerate(TITLE_PRESETS):
                L["preset:" + t] = pygame.Rect(cx - 620 + (i % 3) * 415, 540 + (i // 3) * 104, 400, 90)
            L["kbd"] = pygame.Rect(cx - 330, 780, 310, 110)
            L["ok"] = pygame.Rect(cx + 20, 780, 310, 110)
        return L

    if sess is not None:
        if sess.host:
            ensure_dir()
        state = "room"
        ui.enter()
        ui.toast("방이 그대로예요 — 준비하면 바로 다시 시작!", (70, 150, 255))
        if not sess.host:
            joined_at = None

    while True:
        mkey = None
        key_in = None
        wheel = 0
        text_in = ""
        L = layout()
        ui.update_mouse()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                close_all()
                return None
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                for k, r in L.items():
                    if r.collidepoint(ev.pos):
                        mkey = k
                        break
            if ev.type == pygame.MOUSEWHEEL:
                wheel -= ev.y
            if ev.type == pygame.TEXTINPUT:
                text_in += ev.text
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    mkey = "back"
                elif ev.key == pygame.K_BACKSPACE:
                    key_in = "⌫"
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    key_in = "ok"
                elif state == "join" and pygame.K_0 <= ev.key <= pygame.K_9:
                    mkey = "k" + chr(ev.key)
        if mkey:
            ui.press(mkey)
        if state == "list":
            n_rooms = len(rdir.list()) if rdir else 0
            list_scroll = max(0, min(list_scroll + wheel, max(0, n_rooms - 6)))

        # ---------- 상태 처리 ----------
        if mkey == "back":
            if state == "title":
                go("room")
                try:
                    pygame.key.stop_text_input()
                except Exception:
                    pass
            elif state == "room":
                leave_room()
                code_in = ""
                go("menu")
            elif state in ("list", "join"):
                code_in = ""
                go("menu")
            else:
                close_all()
                return None
        elif state == "menu":
            if mkey == "host":
                start_host()
            elif mkey == "list":
                ensure_dir()
                list_scroll = 0
                go("list")
            elif mkey == "join":
                go("join")
        elif state == "list":
            if mkey == "join":
                go("join")
            elif mkey and mkey.startswith("enter:"):
                for c, d in (rdir.list() if rdir else []):
                    if c == mkey[6:] and d.get("n", 1) >= d.get("x", 2):
                        ui.toast("가득 찬 방이에요")
                        mkey = None
                if mkey:
                    start_join(mkey[6:])
        elif state == "join":
            k = mkey[1:] if mkey and mkey.startswith("k") else key_in
            if k == "⌫":
                code_in = code_in[:-1]
            elif k in ("참가", "ok"):
                if len(code_in) == 6:
                    start_join(code_in)
                else:
                    ui.toast("6자리 코드를 입력해 주세요")
            elif k and k.isdigit() and len(code_in) < 6:
                code_in += k
        elif state == "room" and sess is not None:
            if mkey and mkey.startswith("q:"):
                if not sess.send_chat(mkey[2:]):
                    ui.toast("너무 빨라요! %.1f초 뒤에 다시" % max(0.1, sess.chat_cooldown()), (255, 180, 90))
            elif mkey == "chatbox":
                chat_focus = True
                try:
                    pygame.key.start_text_input()
                except Exception:
                    pass
            elif mkey == "send" or (key_in == "ok" and chat_buf.strip()):
                if chat_buf.strip():
                    if sess.send_chat(chat_buf):
                        chat_buf = ""
                    else:
                        ui.toast("너무 빨라요! %.1f초 뒤에 다시" % max(0.1, sess.chat_cooldown()), (255, 180, 90))
            elif key_in == "⌫" and chat_focus:
                chat_buf = chat_buf[:-1]
            if text_in:
                chat_focus = True
                chat_buf = (chat_buf + text_in)[:60]
            if mkey == "ready":
                if sess.host:
                    sess.host_ready = not sess.host_ready
                    sess.m_dirty = True
                elif sess.got_m:
                    sess.my_ready = not sess.my_ready
            elif sess.host and mkey and mkey.startswith("mode") and mkey[4:].isdigit():
                nm = int(mkey[4:]) - 1
                if nm == 3 and len(sess.guests) > 2:
                    ui.toast("3팀 난전은 3명만 가능해요 — 참가자를 줄여 주세요", (255, 150, 70))
                elif nm != sess.comp:
                    if nm == 3:
                        sess.n = 3
                    elif sess.comp == 3:
                        sess.n = max(2, len(sess.guests) + 1)
                    sess.comp = nm
                    sess.ver += 1
                    sess.host_ready = False
                    sess.guest_ready.clear()
                    sess.m_dirty = True
                    ui.toast("모드: %s — %s" % ROOM_MODES[nm], (70, 150, 255))
            elif sess.host and mkey in ("nminus", "nplus") and sess.comp == 3:
                ui.toast("3팀 난전은 3명 고정이에요", (255, 200, 120))
            elif sess.host and mkey in ("nminus", "nplus"):
                nn = max(2, min(6, sess.n + (1 if mkey == "nplus" else -1)))
                nn = max(nn, len(sess.guests) + 1)
                if nn != sess.n:
                    sess.n = nn
                    sess.ver += 1
                    sess.host_ready = False
                    sess.guest_ready.clear()
                    sess.m_dirty = True
            elif sess.host and mkey == "title":
                title_buf = sess.title
                try:
                    pygame.key.start_text_input()
                except Exception:
                    pass
                go("title")
            elif sess.host and mkey == "kick" and sess.guests:
                sess.kick_guest()
                last_pub = 0.0
                ui.toast("참가자를 추방했어요", (255, 150, 70))
            elif sess.host and mkey == "destroy":
                leave_room()
                code_in = ""
                ui.toast("방을 파괴했어요", (255, 110, 110))
                go("menu")
        elif state == "title" and sess is not None:
            if mkey and mkey.startswith("preset:"):
                title_buf = mkey[7:]
            elif key_in == "⌫":
                title_buf = title_buf[:-1]
            elif mkey == "kbd":
                try:
                    pygame.key.start_text_input()
                except Exception:
                    pass
            elif mkey == "ok" or key_in == "ok":
                sess.title = title_buf.strip()[:20] or "유준의 방"
                sess.ver += 1
                sess.host_ready = False
                sess.guest_ready.clear()
                sess.m_dirty = True
                last_pub = 0.0
                go("room")
                try:
                    pygame.key.stop_text_input()
                except Exception:
                    pass
            if text_in:
                title_buf = (title_buf + text_in)[:20]

        # ---------- 방 진행 ----------
        if state in ("room", "title") and sess is not None:
            if sess.lobby_tick():
                if rdir is not None:
                    rdir.stop()
                return sess
            if getattr(sess, "kick_note", None):
                ui.toast(sess.kick_note, (255, 180, 90))
                sess.kick_note = None
            if sess.closed_reason:
                ui.toast(sess.closed_reason)
                leave_room()
                code_in = ""
                ensure_dir()
                go("list")
            elif not sess.host and not sess.got_m and joined_at and time.time() - joined_at > 15:
                ui.toast("방을 못 찾았어요. 방이 닫혔을 수 있어요")
                leave_room()
                ensure_dir()
                go("list")
            if sess is not None and sess.host and rdir is not None and time.time() - last_pub > 4.0:
                last_pub = time.time()
                rdir.publish(sess.code, sess.title, sess.comp, 1 + len(sess.guests), sess.n)

        # ---------- 그리기 ----------
        L = layout()
        ui.background(screen)
        st = ui.stage_begin(screen)
        back_lab = "← 나가기"
        if state == "room" and sess is not None and sess.host:
            back_lab = "← 방 파괴"
        elif state in ("title", "list", "join"):
            back_lab = "← 뒤로"
        ui.button(st, L["back"], back_lab, "back", (80, 40, 60), size=32)
        ui.text(st, "ONLINE", (cx, 52), 76, (255, 220, 120), center=True)

        if state == "menu":
            ui.text(st, "폰끼리 직접연결(P2P) · 와이파이도 데이터도 OK", (cx, 170), 30, (150, 175, 225), center=True, bold=False)
            ui.button(st, L["host"], "방 만들기", "host", (60, 110, 230), size=54, sub="제목 · 모드(경쟁전/1대1) 설정 · 추방/파괴 가능")
            ui.button(st, L["list"], "열린 방 목록", "list", (80, 70, 200), size=54, sub="지금 열려 있는 방에 바로 입장")
            ui.button(st, L["join"], "방 코드로 참가", "join", (45, 130, 130), size=46)
        elif state == "list":
            rooms = rdir.list() if rdir else []
            ui.text(st, "열린 방", (cx, 150), 44, (210, 225, 255), center=True)
            if not rooms:
                dots = "." * (1 + int(time.time() * 2) % 3)
                ui.text(st, "열린 방이 없어요 · 직접 만들어 보세요" + dots, (cx, 440), 40, (170, 185, 220), center=True)
            for i, (code, d) in enumerate(rooms[list_scroll:list_scroll + 6]):
                r = L.get("enter:" + code)
                if r is None:
                    continue
                full = d.get("n", 1) >= d.get("x", 2)
                rr = ui.button(st, r, "", "enter:" + code, (44, 58, 130) if not full else (46, 48, 64), enabled=not full)
                ui.text(st, _clip(_dy.font(44), d.get("t", "방"), 820), (rr.x + 36, rr.y + 10), 44)
                mt = ROOM_MODES[d.get("m", 0)][0] if 0 <= d.get("m", 0) < len(ROOM_MODES) else "?"
                ui.text(st, "%s · %d/%d명 · 코드 %s" % (mt, d.get("n", 1), d.get("x", 2), code), (rr.x + 36, rr.y + 62), 28, (190, 210, 255), bold=False)
                ui.badge(st, (rr.right - 130, rr.centery), "입장" if not full else "가득 참", (50, 170, 90) if not full else (150, 70, 70))
            ui.button(st, L["join"], "방 코드로 참가", "join", (50, 60, 120), size=34)
            ui.button(st, L["refresh"], "새로고침", "refresh", (40, 100, 100), size=34)
        elif state == "join":
            ui.text(st, "방 코드 입력", (cx, 170), 40, (210, 225, 255), center=True)
            shown = (code_in + "·" * (6 - len(code_in)))
            ui.text(st, " ".join(shown), (cx, 215), 84, (255, 255, 255), center=True)
            for k in ["1", "2", "3", "4", "5", "6", "7", "8", "9", "⌫", "0", "참가"]:
                ui.button(st, L["k" + k], k, "k" + k, (50, 130, 70) if k == "참가" else (46, 60, 130), size=54)
        elif state == "room" and sess is not None:
            host = sess.host
            t_now = time.time()
            ui.panel(st, (110, 160, 860, 540))
            ui.panel(st, (1010, 160, 860, 540))
            ui.text(st, _clip(_dy.font(64), sess.title, 580), (150, 200), 64)
            if host:
                ui.button(st, L["title"], "제목 변경", "title", (70, 70, 150), size=30)
            ui.text(st, "방 코드  %s" % sess.code, (150, 300), 40, (170, 195, 245))
            if sess.rounds:
                ui.text(st, "%d판 끝! 같은 방으로 돌아왔어요" % sess.rounds, (150, 360), 30, (120, 230, 160), bold=False)
            ui.text(st, "게임 모드" if host else "게임 모드 (방장이 정해요)", (150, 440), 30, (150, 175, 225), bold=False)
            for i, (lab, _ds) in enumerate(ROOM_MODES):
                r = pygame.Rect(150 + (i % 4) * 200, 480 + (i // 4) * 92, 190, 82)
                active = sess.comp == i
                col = ((60, 150, 90) if i < 2 else (150, 80, 190)) if active else ((38, 44, 84) if host else (30, 34, 58))
                ui.button(st, r, lab, "mode%d" % (i + 1) if host else "m%d" % i, col, enabled=host, size=28)
            _cm = ROOM_MODES[sess.comp] if 0 <= sess.comp < len(ROOM_MODES) else ROOM_MODES[0]
            ui.text(st, _cm[1], (150, 666), 24, (200, 170, 255) if sess.comp >= 2 else (140, 160, 205), bold=False)
            _tm = team_members(sess.n)
            _tl = "%d명 · %d대%d" % (sess.n, len(_tm[0]), len(_tm[1]))
            if None in _tm[0] + _tm[1]:
                _tl += " (AI 1)"
            if sess.comp == 3:
                _tl = "3명 · 1대1대1"
            if host:
                ui.button(st, L["nminus"], "◀", "nminus", (46, 60, 130), size=34, enabled=sess.comp != 3 and sess.n > max(2, len(sess.guests) + 1))
                ui.button(st, L["nplus"], "▶", "nplus", (46, 60, 130), size=34, enabled=sess.comp != 3 and sess.n < 6)
                ui.text(st, _tl, (345, 600), 30, (255, 230, 150), center=True)
            else:
                ui.text(st, "인원 " + _tl, (150, 600), 30, (255, 230, 150))
            # 플레이어 칸
            g_ready = (host and sess.guests and all(sess.guest_ready.get(g) for g in sess.guests)) if host else sess.my_ready
            _ng = len(sess.guests) if host else getattr(sess, "n_guests", 1)
            rows = []
            _mem = team_members(sess.n)
            if sess.comp == 3:
                _mem = [[0], [1], [2]]
            for _t in range(len(_mem)):
                for _j, _p in enumerate(_mem[_t]):
                    ccol = ((90, 170, 255), (255, 120, 120), (120, 230, 120))[_t] if sess.comp == 3 else ((90, 170, 255) if _t == 0 else (255, 120, 120))
                    if _p is None:
                        rows.append(("AI", True, True, (150, 150, 170), _t, _j))
                    elif _p == 0:
                        rows.append(("P1 방장", True, sess.host_ready, ccol, _t, _j))
                    else:
                        _here = _p <= _ng
                        _rd = (sess.guest_ready.get(sess.guests[_p - 1]) if host and _p - 1 < len(sess.guests) else (sess.my_ready if not host else False))
                        rows.append(("P%d" % (_p + 1), _here, bool(_rd), ccol, _t, _j))
            _cols = max(len(_mem[0]), 1)
            _cw = (800 - (_cols - 1) * 10) // _cols
            for i, (nm, here, rd, ccol, _t, _j) in enumerate(rows):
                r = pygame.Rect(1040 + _j * (_cw + 10), (160 + _t * 78) if sess.comp == 3 else (180 + _t * 110), _cw, 72 if sess.comp == 3 else 96)
                pygame.draw.rect(st, (14, 18, 40, 220), r, border_radius=18)
                pygame.draw.rect(st, ccol if here else (70, 76, 110), r, 3, border_radius=18)
                pulse = 0.5 + 0.5 * math.sin(t_now * 3 + i)
                pygame.draw.circle(st, ccol if here else (60, 64, 92), (r.x + 60, r.centery), 34 + (int(4 * pulse) if rd else 0))
                ui.text(st, nm[:2], (r.x + 60, r.centery - 20), 30, (20, 20, 30), center=True, shadow=False)
                ui.text(st, nm, (r.x + 110, r.y + 10), 30)
                if not here:
                    dots = "." * (1 + int(t_now * 2) % 3)
                    ui.text(st, "대기" + dots, (r.x + 110, r.y + 54), 24, (170, 175, 200), bold=False)
                elif nm != "AI":
                    ui.badge(st, (r.x + 170, r.y + (54 if sess.comp == 3 else 72)), "준비" if rd else "대기", (50, 170, 90) if rd else (110, 100, 60))
            # ---- 채팅 ----
            ui.text(st, "채팅", (1040, 398), 26, (150, 175, 225), bold=False)
            logr = pygame.Rect(1030, 426, 810, 122)
            pygame.draw.rect(st, (10, 14, 34, 200), logr, border_radius=12)
            lines = []
            for (cp, ct, cts) in sess.chat[-4:]:
                lines.append((cp, ct))
            for li, (cp, ct) in enumerate(lines):
                nm = "P%d" % (cp + 1)
                ui.text(st, nm, (logr.x + 14, logr.y + 6 + li * 29), 24, (90, 170, 255) if cp == 0 else (255, 130, 130), shadow=False)
                ui.text(st, _clip(_dy.font(24, False), ct, 700), (logr.x + 64, logr.y + 6 + li * 29), 24, (235, 240, 255), bold=False, shadow=False)
            if not lines:
                ui.text(st, "아직 대화가 없어요 · 아래에서 인사해 봐요", (logr.x + 14, logr.y + 46), 24, (120, 135, 175), bold=False, shadow=False)
            for qt in QUICK:
                ui.button(st, L["q:" + qt], qt, "q:" + qt, (50, 60, 120), size=26)
            cb = L["chatbox"]
            ui.panel(st, cb, (14, 18, 40, 235), (255, 220, 120) if chat_focus else (90, 110, 190))
            if chat_buf or chat_focus:
                cur = "|" if int(time.time() * 2) % 2 == 0 and chat_focus else ""
                ui.text(st, _clip(_dy.font(28, False), chat_buf, 600) + cur, (cb.x + 16, cb.y + 16), 28, bold=False, shadow=False)
            else:
                ui.text(st, "여기를 눌러 채팅 입력", (cb.x + 16, cb.y + 18), 26, (120, 135, 175), bold=False, shadow=False)
            ui.button(st, L["send"], "전송", "send", (50, 140, 90), size=30)
            if host and "kick" in L:
                ui.button(st, L["kick"], "추방", "kick", (170, 70, 50), size=34)
            pst = getattr(sess.tr, "p2p_status", None)
            if pst and (sess.guests or not host):
                ps = pst()
                if ps["ok"]:
                    ptx = "연결: " + sess.tr.path_name() + ("  핑 %dms" % ps["ms"] if ps["ms"] is not None else "")
                elif ps["hint"]:
                    ptx = ps["hint"]
                else:
                    ptx = "폰끼리 직접 연결하는 중" + "." * (1 + int(t_now * 2) % 3) + ("  (%d초)" % ps["sec"] if ps["sec"] >= 3 else "")
                ui.text(st, ptx, (cx, 730), 28 if ps["ok"] or not ps["hint"] else 32, (140, 255, 160) if ps["ok"] else (255, 200, 130), center=True, bold=bool(ps["hint"]))
            mine_ready = sess.host_ready if host else sess.my_ready
            can = host or sess.got_m
            lab = ("준비 취소" if mine_ready else "준비") if can else "방 정보 받는 중…"
            if host and not sess.guests:
                lab = "준비 (참가자 기다리는 중)" if not mine_ready else "준비 취소"
            ui.button(st, L["ready"], lab, "ready", (160, 90, 40) if mine_ready else (50, 150, 80), size=52, enabled=can)
            if mine_ready and not sess.go:
                ui.text(st, "상대도 준비하면 바로 시작돼요", (cx, 1015), 28, (255, 230, 150), center=True, bold=False)
            elif sess.go:
                ui.text(st, "곧 시작!" if sess.p2p_ready() else "직접연결이 되면 바로 시작돼요", (cx, 1015), 28, (150, 255, 190), center=True, bold=False)
            if host:
                ui.button(st, L["destroy"], "방 파괴", "destroy", (130, 40, 50), size=34)
        elif state == "title":
            ui.text(st, "방 제목", (cx, 220), 46, (255, 220, 120), center=True)
            box = pygame.Rect(cx - 620, 300, 1240, 120)
            ui.panel(st, box, (18, 22, 48, 235), (130, 160, 255))
            ui.text(st, title_buf + ("|" if int(time.time() * 2) % 2 == 0 else ""), (box.x + 30, box.centery - 30), 56)
            ui.text(st, "키보드로 입력하거나 아래에서 골라요 (최대 20자)", (cx, 450), 28, (150, 175, 225), center=True, bold=False)
            for i, tt in enumerate(TITLE_PRESETS):
                ui.button(st, L["preset:" + tt], tt, "preset:" + tt, (46, 60, 130), size=34)
            ui.button(st, L["kbd"], "키보드 열기", "kbd", (50, 60, 100), size=32)
            ui.button(st, L["ok"], "확인", "ok", (50, 140, 75), size=44)
        ui.stage_end(screen)
        ui.draw_toasts(screen)
        pygame.display.flip()
        clk.tick(60)



# ---- 오프라인(로컬 1:1 등)에서도 쓰는 핀 ----
class _LocalPins:
    PIN_CD = 2.5

    def __init__(self):
        self.pins = []
        self.last_pin = 0.0
        self.prev_mouse = False
        self.prev_keys = set()

    def my_pid(self):
        return 0

    def pin_cooldown(self):
        return max(0.0, self.PIN_CD - (time.time() - self.last_pin))

    def send_pin(self, i):
        now = time.time()
        if now - self.last_pin < self.PIN_CD or not (0 <= i < len(PINS)):
            return False
        self.last_pin = now
        self.pins.append((0, i, now))
        self.pins = self.pins[-12:]
        return True


_LP = [None]


def _touch_taps(sess, W):
    """모바일: 어떤 손가락이든(이동 중 두 번째 손가락 포함) 탭을 핀에 전달. 터치 UI가 없으면 None."""
    try:
        import touchui as _tu
        if not _tu.OVERLAY:
            return None
        taps = _tu.TAPS[:]
        del _tu.TAPS[:]
    except Exception:
        return None
    for pos in taps:
        pin_handle(sess, pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1), W)
    return True


def local_pin_frame(world, screen):
    """오프라인 월드 그리기 직후 호출: 입력(마우스/터치 엣지, F1~F7) 폴링 + 말풍선/버튼 그리기"""
    if _PIN_IN_NET[0]:
        return
    if _LP[0] is None:
        _LP[0] = _LocalPins()
    lp = _LP[0]
    W = screen.get_width()
    if _touch_taps(lp, W) is None:
        down = pygame.mouse.get_pressed()[0]
        if down and not lp.prev_mouse:
            ev = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pygame.mouse.get_pos(), button=1)
            pin_handle(lp, ev, W)
        lp.prev_mouse = down
    draw_pins(lp, world, screen)
    draw_pin_ui(lp, screen)


# ======================= 치트 · 새 방 알람 (게임 전체에서 동작) =======================
MY_CODES = set()
CHEAT = set()                       # 켜 둔 치트 이름
CHEAT_ITEMS = [("AutoDodge", "자동 회피·점멸"), ("AutoSkill", "자동 스킬"), ("Edge", "쿨타임 8% 단축"), ("GodMode", "무적"), ("FullHyperCharge", "풀 하이퍼"), ("ESP", "ESP"), ("Hitbox", "히트박스")]
_G = {"panel": False, "slash": -9.0, "dir": None, "seen": set(), "banner": None, "next": 0.0, "world": None}


def _cheat_flags():
    return (1 if "GodMode" in CHEAT else 0) | (2 if "FullHyperCharge" in CHEAT else 0) | (4 if "Edge" in CHEAT else 0)


def _edge(p):
    """쿨타임 8% 단축: 1틱마다 남은 시간을 조금 더 줄인다."""
    for n in ("skill_q", "skill_e"):
        sk = getattr(p, n, None)
        if sk is not None and hasattr(sk, "ready_at"):
            sk.ready_at -= DT * 0.087


def _cheat_step(sess, world):
    """온라인: 무적/하이퍼는 양쪽이 같은 틱에 적용해야 화면이 안 어긋난다."""
    world._online = True
    _G["world"] = world
    try:
        fl = _cheat_flags()
        if sess.pid is not None and fl != getattr(sess, "cheat_sent", 0):
            sess.cheat_sent = fl
            T = sess.tick + 45
            sess.__dict__.setdefault("cheat_sched", {}).setdefault(T, []).append((sess.pid, fl))
            sess._tx(b"X", bytes([sess.epoch & 255]) + struct.pack("<IBB", T, sess.pid, fl), True)
        st = sess.__dict__.setdefault("cheat_state", {})
        for pid, f in sess.__dict__.get("cheat_sched", {}).pop(sess.tick, []):
            st[pid] = f
        world.net_god = tuple(t for t, f in st.items() if f & 1)
        for p in world.players:
            if st.get(p.team, 0) & 2 and p.alive:
                p.hyper_charge = p.hyper_charge_max
                p.hyper_charge_active = True
                p.hyper_charge_until = world.time + 1.0
        for p in world.players:
            if st.get(p.team, 0) & 4 and p.alive:
                _edge(p)
        for n in ("ESP", "Hitbox"):
            world.cheat.flags[n] = n in CHEAT
    except Exception:
        pass


def _cheat_bits(bits, world=None):
    """자동 회피·점멸·슬라이딩·스킬: 내 입력만 바꾸므로 온라인 동기화에 안전."""
    w = world or _G.get("world")
    if w is None or not (CHEAT & {"AutoDodge", "AutoSkill"}):
        return bits
    try:
        import touchui as tu
        me = w._find_me() if getattr(w, "_online", False) else w.human
        if not me.alive or w.state != "playing":
            return bits
        danger = None
        for b in w.bullets:
            if not b.alive or b.owner is None or b.owner.team == me.team:
                continue
            rel = me.pos - b.pos
            v = b.vel
            if rel.length_squared() > 90000 or v.length_squared() == 0:
                continue
            t = rel.dot(v) / v.length_squared()
            if 0 < t < 0.6 and (rel - v * t).length() < me.radius + b.radius + 14 and (danger is None or t < danger[0]):
                danger = (t, rel, v)
        if danger and "AutoDodge" in CHEAT:
            t, rel, v = danger
            side = 1 if v.x * rel.y - v.y * rel.x >= 0 else -1
            dx, dy = -v.y * side, v.x * side
            bits &= ~(tu.B_UP | tu.B_DOWN | tu.B_LEFT | tu.B_RIGHT)
            if abs(dx) > abs(dy) * 0.4:
                bits |= tu.B_RIGHT if dx > 0 else tu.B_LEFT
            if abs(dy) > abs(dx) * 0.4:
                bits |= tu.B_DOWN if dy > 0 else tu.B_UP
            if t < 0.16:                                  # 맞기 직전에만 점멸·슬라이딩
                bits |= tu.B_BLINK | tu.B_SLIDE
        if "AutoSkill" in CHEAT:
            foes = [e for e in w.players if e.alive and e.team != me.team and e.archetype != "heist_safe"]
            if foes:
                dist = min((e.pos - me.pos).length() for e in foes)
                spec = getattr(sys.modules.get(type(w).__module__), "_SU", {}).get(me.archetype, {})
                kinds = spec.get("i", ["attack", "attack"])
                rng = spec.get("r", [None, None])
                for i, (bit, sk) in enumerate(((tu.B_Q, me.skill_q), (tu.B_E, me.skill_e))):
                    if sk is None or w.time < sk.ready_at:
                        continue
                    if kinds[i] in ("heal", "shield"):
                        use = bool(danger) or me.hp < me.max_hp * 0.55
                    else:
                        reach = rng[i][1] if rng[i] else getattr(me, "range", 400)
                        use = dist <= reach * 0.9
                    if use:
                        bits |= bit
    except Exception:
        pass
    return bits


def cheat_offline(world):
    """온라인이 아닌 모드: 기존 치트 메뉴 값에 반영."""
    if getattr(world, "_online", False):
        return
    try:
        _G["world"] = world
        if "Edge" in CHEAT and world.human and world.human.alive:
            _edge(world.human)
        prev = getattr(world, "_cheat_prev", set())
        if prev == CHEAT and "FullHyperCharge" not in CHEAT:
            return
        for n, _k in CHEAT_ITEMS:
            if n in world.cheat.flags and n not in ("AutoDodge", "AutoSkill") and (n in CHEAT or n in prev):
                world.cheat.flags[n] = n in CHEAT
        world._cheat_prev = set(CHEAT)
        if "FullHyperCharge" in CHEAT and world.human:
            p = world.human
            p.hyper_charge = p.hyper_charge_max
            p.hyper_charge_active = True
            p.hyper_charge_until = world.time + 1.0
    except Exception:
        pass


def _panel_rects():
    r = [(n, k, pygame.Rect(640, 90 + i * 98, 700, 86)) for i, (n, k) in enumerate(CHEAT_ITEMS)]
    r.append(("close", "닫기", pygame.Rect(640, 90 + len(CHEAT_ITEMS) * 98, 700, 86)))
    return r


def _tap(x, y):
    b = _G["banner"]
    if _G["panel"]:
        for n, _k, rc in _panel_rects():
            if rc.collidepoint(x, y):
                if n == "close":
                    _G["panel"] = False
                elif n in CHEAT:
                    CHEAT.discard(n)
                else:
                    CHEAT.add(n)
                return True
    if b and pygame.Rect(560, 0, 860, 110).collidepoint(x, y):
        _G["banner"] = None
        return True
    return False


def _font(sz):
    f = _G.setdefault("fonts", {})
    if sz not in f:
        f[sz] = pygame.font.SysFont("malgungothic", sz, True)
    return f[sz]


def _poll_rooms(now):
    if now < _G["next"] or _G["dir"] is None:
        return
    _G["next"] = now + 1.0
    for code, d in _G["dir"].list():
        if code in MY_CODES or code in _G["seen"]:
            continue
        _G["seen"].add(code)
        _G["banner"] = ("새 방이 열렸어요!  [%s]  코드 %s" % (str(d.get("t", "방"))[:14], code), now + 6.0)


def _draw_global(surf):
    now = time.time()
    _poll_rooms(now)
    b = _G["banner"]
    if b:
        if now > b[1]:
            _G["banner"] = None
        else:
            rc = pygame.Rect(560, 8, 860, 92)
            pygame.draw.rect(surf, (20, 30, 60), rc, border_radius=20)
            pygame.draw.rect(surf, (255, 210, 60), rc, 5, border_radius=20)
            t = _font(34).render(b[0], True, (255, 255, 255))
            surf.blit(t, (rc.centerx - t.get_width() // 2, rc.centery - t.get_height() // 2))
    if _G["panel"]:
        for n, k, rc in _panel_rects():
            on = n in CHEAT
            pygame.draw.rect(surf, (30, 140, 70) if on else (40, 40, 52), rc, border_radius=16)
            pygame.draw.rect(surf, (230, 230, 240), rc, 3, border_radius=16)
            t = _font(38).render(k if n == "close" else "%s : %s" % (k, "켜짐" if on else "꺼짐"), True, (255, 255, 255))
            surf.blit(t, (rc.centerx - t.get_width() // 2, rc.centery - t.get_height() // 2))


def install_global(rooms=True):
    """검색(/) → 맵(M) 으로 치트 창, 다른 사람이 방을 만들면 어느 화면에서든 알람."""
    if _G.get("installed"):
        return
    _G["installed"] = True
    _oget, _oflip = pygame.event.get, pygame.display.flip
    try:
        import touchui as tu
        tu.TAP_HOOK = _tap
    except Exception:
        tu = None

    def get(*a, **k):
        out = []
        for e in _oget(*a, **k):
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SLASH:
                _G["slash"] = time.time()
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_m and time.time() - _G["slash"] < 2.0:
                _G["slash"] = -9.0
                _G["panel"] = not _G["panel"]
                continue
            elif e.type == pygame.MOUSEBUTTONDOWN and not (tu and tu.OVERLAY) and getattr(e, "button", 0) == 1 and _tap(*e.pos):
                continue
            out.append(e)
        return out

    def flip():
        try:
            _draw_global(pygame.display.get_surface())
        except Exception:
            pass
        _oflip()

    pygame.event.get, pygame.display.flip = get, flip
    if rooms:
        try:
            d = RoomDir()
            if d.start():
                _G["dir"] = d
        except Exception:
            pass
