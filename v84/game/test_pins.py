import os
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); scr=pygame.display.set_mode((1980,1080))
import rating as R, netplay as N
R._PATH='/tmp/rt_pin.json'
d=R.load(); d['best_ti']=20; d['pins']=[7,9,12,14,20,21]; R.save(d)
g=pygame.Surface((1980,1080)); g.fill((14,18,40))
n=len(N.PINS); cols=10
for i in range(n):
    N.draw_pin_icon(g,i,110+(i%cols)*190,100+(i//cols)*190,150,t=1.3)
pygame.image.save(g,'/tmp/pins_all.png')
N._PIN_UI['open']=True; N._PIN_UI['t']=1.0
lp=N._LocalPins(); scr.fill((20,30,50)); N.draw_pin_ui(lp,scr); pygame.image.save(scr,'/tmp/pin_ui.png')
a=R.apply(1,1000); print(a['new_pin'], n)
