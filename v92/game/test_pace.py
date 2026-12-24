"""run_frame 을 두 스레드(두 기기)로 돌려 멈춤/페이싱/동기 확인. 사용: lat loss secs [slowB_ms] [slowA_ms]"""
import os, sys, random, time, threading, struct
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
import pygame
pygame.init(); screen = pygame.display.set_mode((1980, 1080)); font = pygame.font.Font(None, 24)
import brawl as B, netplay as N
lat = float(sys.argv[1]); loss = float(sys.argv[2]); secs = float(sys.argv[3])
slow = [float(sys.argv[5]) / 1000 if len(sys.argv) > 5 else 0.0, float(sys.argv[4]) / 1000 if len(sys.argv) > 4 else 0.0]
hub = N.LoopbackHub(lat, loss)
ids = [N.HOST_ID, 'g%08x' % 1]
ss = [N.Session(hub.transport(ids[0]), ids[0], '123456', n=2, host=True, seed=int(os.environ.get('SEED', 4242))),
      N.Session(hub.transport(ids[1]), ids[1], '123456', n=2, host=False)]
ss[0].host_ready = True; ss[1].my_ready = True
t0 = time.time()
while not all(s.started for s in ss):
    for s in ss:
        s.lobby_tick()
    time.sleep(0.01); assert time.time() - t0 < 15, "handshake timeout"
print("handshake ok D=", [s.D for s in ss])
def mkworld(sess):
    random.seed(sess.seed)
    dm = random.choice(["gemgrab", "knockout", "hotzone"]); mp = B.generate_empty_map()
    pool = B.BRAWLER_TYPES.copy(); random.shuffle(pool)
    a = [pool.pop(0) for _ in range(3)]; b = [pool.pop(0) for _ in range(3)]
    loads = {0: [B.random_loadout_for_brawler(x) for x in a], 1: [B.random_loadout_for_brawler(x) for x in b]}
    w = B.World(screen, font, mode=dm, two_players=True, practice_pair=None, competitive_lineups=(a, b), competitive_loadouts=loads, key_config=B.load_key_config(), is_3p=False, is_training=False, training_brawler=None)
    w.grid = B.GridMap(mode=dm, map_data=mp); w.is_duel_mode = True
    return w
ws = [mkworld(s) for s in ss]
_oad = N.Session.adapt
def _ad(self, stalled_now):
    if stalled_now:
        self._sf = getattr(self, "_sf", 0) + 1
        self.__dict__.setdefault("_stl", []).append((round(time.time() - T_START, 1), self.tick, self.D))
        self._st_t = getattr(self, "_st_t", 0.0) + (time.perf_counter() - getattr(self, "_last_ad", time.perf_counter()))
    self._last_ad = time.perf_counter()
    return _oad(self, stalled_now)
N.Session.adapt = _ad
tls = threading.local()
N.local_bits = lambda: tls.bits()
lock = threading.Lock()
res = [None, None]
T_START = time.time()
def run(i):
    rng = random.Random(10 + i); cur = [0]; cnt = [0]
    def bits():
        cnt[0] += 1
        if cnt[0] % 15 == 0:
            cur[0] = rng.randrange(0, 128)
        return cur[0]
    tls.bits = bits
    clk = pygame.time.Clock()
    end = time.time() + secs
    frames = 0; t_start = time.time(); tick0 = ss[i].tick
    while time.time() < end:
        with lock:
            _ts = time.perf_counter()
            r = N.run_frame(ss[i], ws[i], screen, font, clk)
            _busy = time.perf_counter() - _ts
        if r != "run":
            print("left", i, ss[i].closed_reason); break
        frames += 1
        if slow[i] > 0 and ss[i].last_draw and time.time() - ss[i].last_draw < 0.002:
            time.sleep(slow[i])
        time.sleep(0.0005)
    res[i] = (frames, ss[i].tick - tick0, time.time() - t_start)
th = [threading.Thread(target=run, args=(i,)) for i in range(2)]
for t in th: t.start()
for t in th: t.join()
for i, s in enumerate(ss):
    f, tk, dt = res[i]
    print("dev%d frames %d ticks %d (%.1f tps) stall_frames %d stall_time~%.2fs D=%d margin=%s frame_ms=%.1f" % (i, f, tk, tk / dt, getattr(s, "_sf", 0), getattr(s, "_st_t", 0.0), s.D, getattr(s, "my_margin", None), getattr(s, "my_frame_ms", 0)))
for i, s in enumerate(ss):
    L = getattr(s, "_stl", [])
    print("dev%d stalls at" % i, L[:40])
common = set(ss[0].hashes) & set(ss[1].hashes)
print("common", len(common), "all equal:", all(ss[0].hashes[t] == ss[1].hashes[t] for t in common), "desync", [s.desync_at for s in ss], "resyncs", [getattr(s, "resyncs", 0) for s in ss])
