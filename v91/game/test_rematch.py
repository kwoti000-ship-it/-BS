import os, time, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); pygame.display.set_mode((1980,1080))
import netplay as N
hub = N.LoopbackHub(0.03, 0.05)
H = N.Session(hub.transport(N.HOST_ID), N.HOST_ID, '123456', n=2, host=True, seed=777)
G = N.Session(hub.transport('g00000001'), 'g00000001', '123456', n=2, host=False)
def tick(secs, cond):
    t0=time.time()
    while time.time()-t0<secs and not cond():
        H.lobby_tick(); G.lobby_tick(); time.sleep(0.01)
def start():
    G.my_ready=True; H.host_ready=True; H.m_dirty=True
    tick(8, lambda: H.started and G.started)
    assert H.started and G.started
start(); s1=H.seed; print("1판 시작 ok epoch",H.epoch,G.epoch)
# 입력 몇 틱 주고받기
for _ in range(120):
    H.step_local = None
# 리겜
H.reset_for_rematch(); G.reset_for_rematch()
assert not H.started and not G.started and H.guests and H.epoch==1 and G.epoch==1
tick(4, lambda: G.ver==H.ver and G.got_m)
assert G.ver==H.ver
start()
assert H.epoch==1 and G.epoch==1, (H.epoch,G.epoch)
assert H.seed!=s1 and G.seed==H.seed, (H.seed,G.seed)
print("리겜 ok seed", s1, "->", H.seed, "epoch", H.epoch, G.epoch)
# 추방
H.reset_for_rematch(); G.reset_for_rematch(); tick(2, lambda: False)
H.kick_guest(); tick(2, lambda: G.closed_reason)
assert G.closed_reason=="방장이 추방했어요" and not H.guests, (G.closed_reason,H.guests)
print("추방 ok:", G.closed_reason)
print("ALL OK")
