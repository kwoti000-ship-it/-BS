import os, sys, time
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); scr=pygame.display.set_mode((1980,1080))
import rating as R
R._PATH="/tmp/rating_test2.json"
scr.fill((14,18,38))
n=len(R.TIERS)
for i in range(n):
    x=140+(i%6)*320; y=140+(i//6)*300
    R.draw_emblem(scr,x,y,56,i,1.3)
    f=pygame.font.Font(None,34); scr.blit(f.render(str(i),True,(255,255,255)),(x-8,y+90))
pygame.image.save(scr,'/tmp/emblems.png')
# reset + confirm test
R.apply(1.0,1200,True); R.apply(1.0,1200,True)
posted=[0]; of=pygame.display.flip
def fl():
    posted[0]+=1
    if posted[0]==3: pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(100,1010),button=1))
    if posted[0]==6: pygame.image.save(scr,'/tmp/confirm.png'); pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(990-150,H//2+60 if False else 600),button=1))
    if posted[0]==12: pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,mod=0,unicode='',scancode=0))
    of()
pygame.display.flip=fl
R.stats_screen(scr)
d=R.load(); print("after", d["rating"], d["games"])
