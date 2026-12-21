import os, sys, threading, time, cProfile, pstats
os.environ.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',BS_FORCE_FONT='1',BS_TOUCH='1')
import pygame
import touchui; touchui.install_early()
import brawl
st={'n':0,'t0':None}
_f=pygame.display.flip
def _flip():
    _f()
    if touchui.in_match:
        if st['t0'] is None: st['t0']=time.time()
        st['n']+=1
        if st['n']>=240: raise SystemExit
pygame.display.flip=_flip
def drv():
    time.sleep(2.0)
    y=brawl.LOBBY_Y0+4*brawl.LOBBY_ROW+brawl.LOBBY_ROW//2
    g=touchui._geom; pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(int(990*g['sc']+g['ox']),int(y*g['sc']+g['oy'])),button=1))
threading.Thread(target=drv,daemon=True).start()
pr=cProfile.Profile(); pr.enable()
try: brawl.main()
except SystemExit: pass
pr.disable()
print('frames',st['n'],'sec',time.time()-st['t0'])
st=pstats.Stats(pr)
import io
for nm in ("'fill'","'blit'","scale","flip"):
    print("=====",nm); st.sort_stats("tottime").print_callers(nm)
