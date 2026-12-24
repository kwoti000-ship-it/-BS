import os, sys, time
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); scr=pygame.display.set_mode((1980,1080))
import rating as R
R._PATH="/tmp/rating_test.json"
if os.path.exists(R._PATH): os.remove(R._PATH)
import random; random.seed(5)
for i in range(14): R.apply(1.0 if i%3 else 0.0, 1050+i*20, True)
res=R.apply(1.0,1700,True,mode="온라인")
print(R.tier_label(1000),R.tier_label(1099),R.tier_label(1100),R.tier_label(1766),R.tier_label(4600), R.next_label(1400), res["delta"])
n=[0]; of=pygame.display.flip
def fl():
    n[0]+=1
    if n[0]==80: pygame.image.save(scr,'/tmp/stats.png'); pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,mod=0,unicode='',scancode=0))
    of()
pygame.display.flip=fl
R.stats_screen(scr)
bg=scr.copy(); res["t0"]=time.time()-3.5
R.draw_result(scr,res,bg); pygame.image.save(scr,'/tmp/result.png'); print("ok")
