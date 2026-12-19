"""대기실(준비/모드) 핸드셰이크 + 실제 픽밴/로드아웃 화면 동기화 테스트 (메모리 전송)."""
import os, sys, time, threading, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame
pygame.init(); screen = pygame.display.set_mode((1980, 1080)); font = pygame.font.Font(None, 24)
import brawl as B, netplay as N
hub = N.LoopbackHub(0.03, 0.05)
H = N.Session(hub.transport(N.HOST_ID), N.HOST_ID, '123456', n=2, host=True, seed=777)
G = N.Session(hub.transport('g00000001'), 'g00000001', '123456', n=2, host=False)
H.title = "테스트방"
def tick(secs, cond):
    t0 = time.time()
    while time.time() - t0 < secs and not cond():
        H.lobby_tick(); G.lobby_tick(); time.sleep(0.01)
tick(3, lambda: G.got_m and H.guests)
assert G.got_m and G.title == "테스트방" and len(H.guests) == 1, (G.got_m, G.title, H.guests)
# 모드 변경 -> 참가자 준비 해제
H.comp = 1; H.ver += 1; H.m_dirty = True
G.my_ready = True
tick(2, lambda: G.comp == 1)
assert G.comp == 1 and not G.my_ready
G.my_ready = True; H.host_ready = False
tick(1.5, lambda: False)
assert not H.go and not H.started, "방장 준비 전에 시작되면 안 됨"
H.host_ready = True; H.m_dirty = True
tick(8, lambda: H.started and G.started)
assert H.started and G.started and G.comp == 1 and G.n == 2, (H.started, G.started, G.comp)
print("대기실 OK  D=", H.D, G.D, "comp", G.comp)

# ---- 픽/밴 실제 화면 (호스트=메인스레드, 게스트=스크립트) ----
random.seed(H.seed)
N.COMP = N.CompNet(H)
cg = N.CompNet(G)
fp = N.COMP.first_picker
order = ['h','h','h','g','g','g'] + [('h' if (fp + i) % 2 == 0 else 'g') for i in range(6)]
print("first_picker", fp, "order", order)
names = B.BRAWLER_TYPES
expected = {}
def script():
    time.sleep(1.5)           # 코인토스 연출
    cur = 0
    for k, who in enumerate(order):
        if who == 'g':
            while not cg.my_turn(*cg_state()):
                time.sleep(0.01)
            cg.send_pick(names[k])
        else:
            for _ in range((k - cur) % len(names)):
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT, mod=0, unicode='', scancode=0))
            cur = k
            for _ in range(2):
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode='', scancode=0))
        time.sleep(0.6)
def cg_state():
    return (0, 0) if False else _st[0]
# 게스트가 자기 차례인지 판단하려면 phase/current_picker 를 알아야 함 -> 순서표로 직접 계산
_st = [(0, 0)]
def phase_of(k):
    if k < 3: return (0, 0)
    if k < 6: return (1, 0)
    pk = k - 6
    cur = fp
    return (3, (fp + pk) % 2)
class _Cur: pass
state_k = [0]
cg_state = lambda: phase_of(state_k[0])
def script2():
    time.sleep(4.5)
    cur = 0
    for k, who in enumerate(order):
        state_k[0] = k
        if who == 'g':
            cg.send_pick(names[k])
        else:
            for _ in range((k - cur) % len(names)):
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT, mod=0, unicode='', scancode=0))
            cur = k
            for _ in range(2):
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode='', scancode=0))
        time.sleep(0.7)
    state_k[0] = 99
threading.Thread(target=script2, daemon=True).start()
# 게스트 측에서 호스트의 픽이 도착하는지도 검증
seen_g = []
def watch():
    t0 = time.time()
    while time.time() - t0 < 25:
        seen_g.extend(cg.pop_picks()); time.sleep(0.02)
threading.Thread(target=watch, daemon=True).start()
res = B.select_competitive_lineups(screen, font, "knockout", "평지", B.generate_empty_map())
print("lineups", res)
assert res is not None
t0, t1 = res
# 기대: 순서표대로 index k 브롤러
exp0 = [names[k] for k, w in enumerate(order) if k >= 6 and ((fp + k - 6) % 2 == 0)]
exp1 = [names[k] for k, w in enumerate(order) if k >= 6 and ((fp + k - 6) % 2 == 1)]
assert t0 == exp0 and t1 == exp1, (t0, t1, exp0, exp1)
print("밴/픽 동기화 OK; 호스트 로컬 팀0:", t0, " 상대:", t1, " 게스트가 받은 호스트 액션:", seen_g)
assert [names[k] for k, w in enumerate(order) if w == 'h'] == seen_g, seen_g
print("ALL OK")
