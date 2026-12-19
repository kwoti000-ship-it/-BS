import os, sys, threading, time
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'; os.environ['BS_FORCE_FONT']='1'; os.environ['BS_TOUCH']='1'; os.environ['BS_ASPECT']='2.1667'
import pygame
import touchui; touchui.install_early()
import brawl, netplay as N
want=[]
_f=pygame.display.flip
def _flip():
    _f()
    if want:
        _s=pygame.display.get_surface(); pygame.image.save(_s.get_parent() or _s, want.pop())
pygame.display.flip=_flip
def shot(name):
    want.append(name); time.sleep(0.6)
def drv():
    time.sleep(2.0); shot('/tmp/s_lobby.png')
    # 터치로 [4] 탭: y = Y0 + 4*ROW + ROW/2
    y=brawl.LOBBY_Y0+4*brawl.LOBBY_ROW+brawl.LOBBY_ROW//2
    g=touchui._geom; pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(int(990+g['ox']),int(y)),button=1)); print('geom',g)
    time.sleep(7.0)
    # 가상 조이스틱 눌러보기 (finger 이벤트를 직접 주입)
    touchui._joy.update(id=1, base=(300,800), cur=(420,800)); touchui._btn_fingers[2]='q'
    time.sleep(0.5); shot('/tmp/s_match.png'); time.sleep(0.2); shot('/tmp/s_match2.png')
    os._exit(0)
threading.Thread(target=drv,daemon=True).start()
brawl.main()
