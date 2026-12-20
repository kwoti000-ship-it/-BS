import os, time
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, netplay as N, threading
# 메인 메뉴
for i in range(30):
    B._draw_main_menu(screen, True); time.sleep(0.02)
pygame.image.save(screen,'/tmp/dm_menu.png')
assert B._lobby_hit((300,300)) is not None
# 로비: 방 상태 직접 그리기 (호스트+게스트 있음)
hub=N.LoopbackHub(0.0,0.0)
H=N.Session(hub.transport(N.HOST_ID),N.HOST_ID,'123456',n=2,host=True)
G=N.Session(hub.transport('g00000001'),'g00000001','123456',n=2,host=False)
for _ in range(300): H.lobby_tick(); G.lobby_tick(); time.sleep(0.01)
H.host_ready=True
_f=pygame.display.flip
cnt=[0]
def _flip():
    cnt[0]+=1
    if cnt[0]==90: pygame.image.save(pygame.display.get_surface(),'/tmp/dm_room.png'); pygame.event.post(pygame.event.Event(pygame.QUIT))
    _f()
pygame.display.flip=_flip
def post_later():
    return

    time.sleep(1.2)
    pygame.image.save(pygame.display.get_surface(),'/tmp/dm_room.png')
    pygame.event.post(pygame.event.Event(pygame.QUIT))
threading.Thread(target=post_later,daemon=True).start()
r=N.lobby(screen,font,sess_in=H)
print("lobby returned",r)
