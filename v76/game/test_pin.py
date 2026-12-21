import os, time, sys
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, netplay as N
hub=N.LoopbackHub(0.0,0.0)
H=N.Session(hub.transport(N.HOST_ID),N.HOST_ID,'123456',n=2,host=True,seed=5)
G=N.Session(hub.transport('g00000001'),'g00000001','123456',n=2,host=False)
for _ in range(300): H.lobby_tick(); G.lobby_tick(); time.sleep(0.005)
H.send_chat("안녕 ㅎㅇ"); G.send_chat("ㄱㄱ 준비!")
for _ in range(50): H.pump(); G.pump(); time.sleep(0.01)
assert sorted(c[1] for c in H.chat)==sorted(["안녕 ㅎㅇ","ㄱㄱ 준비!"]) and sorted(c[0] for c in G.chat)==[0,1], (H.chat,G.chat)
assert not H.send_chat('도배'); time.sleep(0.9); assert H.send_chat('두번째')
for _ in range(120): H.pump(); G.pump(); time.sleep(0.01)
assert [c[1] for c in G.chat].count('두번째')==1, G.chat
print('채팅 OK(쿨타임·중복제거)')
assert H.send_pin(0) and not H.send_pin(1)
time.sleep(0.9); assert G.send_pin(1)
assert not G.send_pin(2)
for _ in range(50): H.pump(); G.pump(); time.sleep(0.01)
assert sorted((p[0],p[1]) for p in H.pins)==[(0,0),(1,1)] and sorted((p[0],p[1]) for p in G.pins)==[(0,0),(1,1)], (H.pins,G.pins)
print("핀 OK")
# 로비 스크린샷
import threading
_f=pygame.display.flip; cnt=[0]
def fl():
    cnt[0]+=1
    if cnt[0]==60: pygame.image.save(pygame.display.get_surface(),'/tmp/dm_chat.png'); pygame.event.post(pygame.event.Event(pygame.QUIT))
    _f()
pygame.display.flip=fl
N.lobby(screen,font,sess_in=H)
pygame.display.flip=_f
# 인게임 핀 그리기
screen=pygame.display.set_mode((1980,1080))
import random
mp=B.generate_empty_map()
pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=mp)
H.pins=[]; now=time.time()
H.pins=[(0,0,now-0.5),(1,3,now-0.3)]
N._PIN_UI["open"]=True
for cam in (False,True):
    w._cam_on=False
    screen.fill((30,60,40)); w.draw()
    if cam:
        w._cam_on=True; w._cam_rect=pygame.Rect(400,200,1320,720); w.CAM_ZOOM=1.5
    for _ in range(12): N.draw_pin_ui(H,screen)
    N.draw_hud(H,w,screen,font,True); N.draw_pins(H,w,screen); N.draw_pin_ui(H,screen)
    pygame.image.save(screen,'/tmp/dm_pin%d.png'%cam)
print("DONE")
