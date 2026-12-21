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
TICK_HZ = 60
DT = 1.0 / TICK_HZ

# 입력 비트
B_UP, B_DOWN, B_LEFT, B_RIGHT, B_BLINK, B_Q, B_E = 1, 2, 4, 8, 16, 32, 64


def broker_index_for_code(code):
    d = int(code[0])
    return 0 if d <= 3 else (1 if d <= 6 else 2)


# ----------------------------------------------------------------------------
# 전송 계층
# ----------------------------------------------------------------------------
class MqttTransport:
    """paho-mqtt 기반 전송. role 'h' 는 /h 로 발행하고 /g 를 구독 (g 는 반대)."""

    def __init__(self, host, port, code, role):
        self.host, self.port, self.code, self.role = host, port, code, role
        self.q = queue.Queue()
        self.connected = threading.Event()
        self.client = None
        base = "%s/%s/" % (TOPIC_ROOT, code)
        self.t_out = base + role
        self.t_in = base + ("g" if role == "h" else "h")

    def connect(self, timeout=7.0):
        try:
            import paho.mqtt.client as mqtt
        except Exception:
            return False
        cid = "yjbs-%s-%08x" % (self.role, random.getrandbits(32))
        try:
            c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid, protocol=mqtt.MQTTv311)
        except AttributeError:
            c = mqtt.Client(client_id=cid, protocol=mqtt.MQTTv311)

        def on_connect(client, userdata, flags, rc, *a):
            ok = (rc == 0) or (hasattr(rc, "is_failure") and not rc.is_failure)
            if ok:
                client.subscribe(self.t_in, qos=1)
                self.connected.set()

        def on_message(client, userdata, msg):
            self.q.put(bytes(msg.payload))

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
        return True

    def send(self, payload, reliable=False):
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
        c, self.client = self.client, None
        if c is not None:
            try:
                c.loop_stop()
                c.disconnect()
            except Exception:
                pass


class LoopbackTransport:
    """테스트용: 메모리 안에서 두 세션을 잇는다. latency(초), loss(0~1) 지정 가능."""

    def __init__(self, inbox, outbox, latency=0.0, loss=0.0, rng=None):
        self.inbox, self.outbox = inbox, outbox
        self.latency, self.loss = latency, loss
        self.rng = rng or random.Random(1)
        self._held = []

    def connect(self, timeout=0):
        return True

    def send(self, payload, reliable=False):
        if not reliable and self.rng.random() < self.loss:
            return
        self.outbox.append((time.time() + self.latency, payload))

    def poll(self):
        now = time.time()
        out, keep = [], []
        for t, p in self.inbox:
            (out if t <= now else keep).append((t, p))
        self.inbox[:] = keep
        return [p for _, p in out]

    def close(self):
        pass


def make_loopback_pair(latency=0.0, loss=0.0):
    a, b = [], []
    return (LoopbackTransport(a, b, latency, loss, random.Random(1)),
            LoopbackTransport(b, a, latency, loss, random.Random(2)))


# ----------------------------------------------------------------------------
# 세션 (락스텝)
# ----------------------------------------------------------------------------
class Session:
    def __init__(self, transport, role, code="", seed=None, delay=6):
        self.tr = transport
        self.role = role              # 'h' = 방장(P1), 'g' = 참가자(P2)
        self.code = code
        self.seed = seed if seed is not None else random.getrandbits(32)
        self.D = delay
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
        self.rtt = None
        self.acc = 0.0
        self.last_t = None
        self.stall_since = None
        self.next_ping = 0.0
        self.last_ctrl = 0.0
        self.over_ticks = 0
        self._nonce = random.getrandbits(32)
        self.peer_joined = False
        self.last_resend = 0.0

    # ---- 송신 ----
    def _tx(self, kind, body=b"", reliable=False):
        self.tr.send(kind + body, reliable)

    def send_inputs(self, k):
        n = min(16, k + 1)
        bits = bytes(self.local.get(k - n + 1 + i, 0) for i in range(n))
        self._tx(b"I", struct.pack("<IB", k, n) + bits)

    # ---- 수신 ----
    def pump(self):
        for raw in self.tr.poll():
            if not raw:
                continue
            self.last_rx = time.time()
            kind, body = raw[:1], raw[1:]
            try:
                self._on(kind, body)
            except Exception:
                pass

    def _on(self, kind, body):
        if kind == b"J" and self.role == "h":
            self.peer_joined = True
            if not self.started:
                self._tx(b"S", struct.pack("<IB", self.seed, self.D), True)
        elif kind == b"S" and self.role == "g":
            seed, d = struct.unpack("<IB", body[:5])
            self.seed, self.D = seed, d
            self._tx(b"A", b"", True)
            self._begin()
        elif kind == b"A" and self.role == "h":
            self._begin()
        elif kind == b"I":
            k, n = struct.unpack("<IB", body[:5])
            arr = body[5:5 + n]
            for i, b in enumerate(arr):
                t = k - n + 1 + i
                if t >= 0 and t not in self.remote:
                    self.remote[t] = b
        elif kind == b"C":
            t, h = struct.unpack("<II", body[:8])
            self.peer_hashes[t] = h
            mine = self.hashes.get(t)
            if mine is not None and mine != h and self.desync_at is None:
                self.desync_at = t
        elif kind == b"P":
            self._tx(b"O", body)
        elif kind == b"O":
            (t0,) = struct.unpack("<d", body[:8])
            r = (time.time() - t0) * 1000.0
            self.rtt = r if self.rtt is None else self.rtt * 0.8 + r * 0.2
        elif kind == b"Q":
            self.closed_reason = "상대가 방을 나갔어요"

    def _begin(self):
        if self.started:
            return
        self.started = True
        for t in range(self.D):
            self.local[t] = 0
            self.remote[t] = 0
        self.last_rx = time.time()

    # ---- 로비 단계 ----
    def lobby_tick(self):
        """방 참가/생성 핸드셰이크 진행. started 되면 True."""
        self.pump()
        now = time.time()
        if now - self.last_ctrl > 0.6:
            self.last_ctrl = now
            if self.role == "g" and not self.started:
                self._tx(b"J", struct.pack("<I", self._nonce), True)
            elif self.role == "h" and self.peer_joined and not self.started:
                self._tx(b"S", struct.pack("<IB", self.seed, self.D), True)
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
        return (t in self.local) and (t in self.remote)

    def advance(self, local_bits_now):
        """tick+D 시점 로컬 입력을 확정해 보내고, 상대 입력이 있으면 한 틱 실행 가능 상태를 반환."""
        tgt = self.tick + self.D
        if tgt not in self.local:
            self.local[tgt] = local_bits_now
        if tgt > self.sent_upto and (tgt % 2 == 0 or tgt - self.sent_upto >= 2):
            self.send_inputs(tgt)
            self.sent_upto = tgt
        return self.can_step()

    def bits_for_tick(self):
        t = self.tick
        a, b = self.local[t], self.remote[t]
        return (a, b) if self.role == "h" else (b, a)   # (P1, P2)

    def finish_tick(self, world):
        t = self.tick
        self.local.pop(t - 40, None)
        self.remote.pop(t - 40, None)
        if t % 60 == 59:
            h = state_hash(world)
            self.hashes[t] = h
            self._tx(b"C", struct.pack("<II", t, h))
            ph = self.peer_hashes.get(t)
            if ph is not None and ph != h and self.desync_at is None:
                self.desync_at = t
            for old in [x for x in self.hashes if x < t - 600]:
                self.hashes.pop(old, None)
                self.peer_hashes.pop(old, None)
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


def keys_from_bits(world, bits1, bits2):
    kc = getattr(world, "key_config", {}) or {}
    p1 = kc.get("p1", {})
    p2 = kc.get("p2", {})
    K = pygame
    s = set()
    for bits, (u, d, l, r), cfg, dflt in (
        (bits1, (K.K_w, K.K_s, K.K_a, K.K_d), p1, (K.K_f, K.K_q, K.K_e)),
        (bits2, (K.K_UP, K.K_DOWN, K.K_LEFT, K.K_RIGHT), p2, (K.K_DELETE, K.K_PAGEUP, K.K_PAGEDOWN)),
    ):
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
    b1, b2 = sess.bits_for_tick()
    orig = pygame.key.get_pressed
    pygame.key.get_pressed = lambda: keys_from_bits(world, b1, b2)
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
    while sess.acc >= 1.0 and steps < 5:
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
            sess.send_inputs(sess.sent_upto)
        if sess.stall_since is None:
            sess.stall_since = t_now
    else:
        sess.stall_since = None
    if world.state == "match_over" and sess.over_ticks > 180:
        sess.close()
        return "leave"

    # 그리기 (그리기에서 쓰는 random 이 시뮬레이션 난수열을 건드리지 않게 보존)
    st = random.getstate()
    screen.fill((0, 0, 0))
    world.draw()
    random.setstate(st)
    draw_hud(sess, world, screen, font, stalled)
    pygame.display.flip()
    clock.tick(TICK_HZ)
    return "run"


def draw_hud(sess, world, screen, font, stalled):
    W, H = screen.get_size()
    try:
        idx = 0 if sess.role == "h" else 1
        hum = world.humans[idx] if len(world.humans) > idx else None
        if hum is not None and hum.alive:
            x, y = int(hum.pos.x), int(hum.pos.y) - int(getattr(hum, "radius", 20)) - 34
            pygame.draw.polygon(screen, (255, 235, 90), [(x - 14, y - 16), (x + 14, y - 16), (x, y + 6)])
            pygame.draw.polygon(screen, (0, 0, 0), [(x - 14, y - 16), (x + 14, y - 16), (x, y + 6)], 2)
    except Exception:
        pass
    ping = "핑 --" if sess.rtt is None else "핑 %dms" % int(sess.rtt)
    who = "방장(P1)" if sess.role == "h" else "참가자(P2)"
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
        _Btn((W // 2 - 380, 330, 760, 130), "방 만들기 (내가 방장)", "host"),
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

    def start_host():
        nonlocal sess, msg, state
        order = list(range(len(BROKERS)))
        random.shuffle(order)
        for bi in order:
            host, port = BROKERS[bi]
            first = random.choice({0: "0123", 1: "456", 2: "789"}[bi])
            code = first + "".join(random.choice("0123456789") for _ in range(5))
            tr = MqttTransport(host, port, code, "h")
            screen_msg("서버(릴레이) 연결 중… " + host)
            if tr.connect():
                sess = Session(tr, "h", code)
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
        tr = MqttTransport(host, port, code, "g")
        screen_msg("방에 접속 중… " + host)
        if tr.connect():
            sess = Session(tr, "g", code)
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
            if key_in == "host":
                msg = ""
                start_host()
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
        title = big.render("온라인 1:1 듀얼", True, (255, 220, 120))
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
            s = mid.render("친구가 이 코드를 입력하면 자동으로 시작돼요", True, (180, 210, 255))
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
