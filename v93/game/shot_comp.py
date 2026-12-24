import os, sys, threading, time
os.environ.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',BS_FORCE_FONT='1',BS_TOUCH='1',BS_ASPECT='2.1667',ANDROID_ARGUMENT='/tmp/aa',ANDROID_PRIVATE='/tmp/aa')
import pygame
import touchui; touchui.install_early()
import brawl as B
pygame.init(); pygame.font.init()
scr=pygame.display.set_mode((1980,1080)); font=pygame.font.SysFont(None,28)
want=[]
_f=pygame.display.flip
def _flip():
    _f()
    if want:
        s=pygame.display.get_surface(); pygame.image.save(s.get_parent() or s, want.pop())
pygame.display.flip=_flip
def drv():
    time.sleep(2.5); want.append('/tmp/c1.png'); time.sleep(0.8)
    # 캐릭터 하나 탭 (중앙부)
    g=touchui._geom
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(int(700+g['ox']),400),button=1)); time.sleep(0.6)
    want.append('/tmp/c2.png'); time.sleep(0.8); os._exit(0)
threading.Thread(target=drv,daemon=True).start()
modes=[k for k in dir(B) if 'MAP' in k.upper()][:3]
B.select_competitive_lineups(scr,font,"knockout","기본",B.generate_empty_map())
