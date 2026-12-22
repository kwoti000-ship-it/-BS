import os, sys, time, threading, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame
pygame.init(); screen = pygame.display.set_mode((1980, 1080)); font = pygame.font.Font(None, 24)
import brawl as B, netplay as N
hub = N.LoopbackHub(0.02, 0.05)
H = N.Session(hub.transport(N.HOST_ID), N.HOST_ID, '1', n=2, host=True, seed=5)
G = N.Session(hub.transport('g00000001'), 'g00000001', '1', n=2, host=False)
H.started = G.started = True; H.ids = {'g00000001': 1}; G.ids = {N.HOST_ID: 0}
H.pid, G.pid = 0, 1
lin = (['ranger','tank','assassin'], ['guardian','vanguard','storm'])
cg = N.CompNet(G); N.COMP = N.CompNet(H)
rects = []
orig = pygame.draw.rect
def rec(surf, col, r, *a, **k):
    rr = pygame.Rect(r)
    if (rr.w, rr.h) == (140, 36): rects.append(rr)
    return orig(surf, col, r, *a, **k)
pygame.draw.rect = rec
def clicker():
    time.sleep(1.5)
    r = rects[-1]
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=r.center, button=1))
threading.Thread(target=clicker, daemon=True).start()
# 게스트: 자기 팀(1) 로드아웃 전송
guest_lo = [B.random_loadout_for_brawler(a) for a in lin[1]]
def gsend():
    import json
    for _ in range(40):
        G._tx(b"L", json.dumps(guest_lo).encode(), True); time.sleep(0.3)
threading.Thread(target=gsend, daemon=True).start()
lo = B.select_competitive_loadouts(screen, font, lin)
assert lo is not None
print("plan size ok; my team len", len(lo[0]))
res = N.COMP.exchange_loadouts(screen, font, lo)
assert res[1] == guest_lo, (res[1], guest_lo)
print("로드아웃 교환 OK")
