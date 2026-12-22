import os, sys, time, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,28)
import brawl as B
B.TOUCHUI.data_dir = lambda: "/tmp"
if os.path.exists("/tmp/pick_prefs.json"): os.remove("/tmp/pick_prefs.json")
B.FPS=60
script=eval(sys.argv[1])   # [(t, kind, arg)]
t0=time.time(); done=set(); of=pygame.display.flip
def fl():
    t=time.time()-t0
    for i,(tt,k,a) in enumerate(script):
        if t>=tt and i not in done:
            done.add(i)
            if k=='key': pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=a,mod=0,unicode='',scancode=0))
            elif k=='click': pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=a,button=1))
            elif k=='shot': pygame.image.save(screen,a)
            elif k=='quit': pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,mod=0,unicode='',scancode=0))
    of()
pygame.display.flip=fl
B.select_competitive_lineups(screen,font,"knockout","m",None)
print(open('/tmp/pick_prefs.json').read() if os.path.exists('/tmp/pick_prefs.json') else 'no prefs')
