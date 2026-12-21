import os, time, sys
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080))
import rating as R
if os.path.exists(R._PATH): os.remove(R._PATH)
out=[]
for rs,opp in [(1,1000),(1,1020),(0,1000),(1,1100),(1,1150),(1,1250),(1,1300),(0.5,1200)]:
    r=R.apply(rs,opp); out.append((r['old'],r['new'],r['delta']))
print(out)
res=R.apply(1,1200)
res["t0"]=time.time()-0
bg=pygame.Surface((1980,1080)); bg.fill((30,60,40))
for ts in (0.5,1.4,2.4,3.5):
    res["t0"]=time.time()-ts
    R._conf.clear(); res.pop("started_conf",None)
    R.draw_result(screen,res,bg)
    pygame.image.save(screen,'/tmp/rt_%d.png'%int(ts*10))
