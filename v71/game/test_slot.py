import os
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); scr=pygame.display.set_mode((1980,1080))
import rating as R, netplay as N, touchui as T
R._PATH='/tmp/rt_slot.json'
d=R.load(); d['rating']=1500; d['pins']=[7,9,12,14,20,21]; R.save(d)
n=[0]; of=pygame.display.flip
def fl():
    n[0]+=1
    if n[0]==2: pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(990-74*0,240),button=1))
    if n[0]==3:
        sl=R.pin_slots()[1]; print("slots",sl)
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(990,476),button=1))
    if n[0]==5: pygame.image.save(scr,'/tmp/slot.png'); pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,mod=0,unicode='',scancode=0))
    of()
pygame.display.flip=fl
R.pin_slot_screen(scr); print("after",R.pin_slots())
# multitouch tap
T.OVERLAY=True; T.TAPS[:]=[]
lp=N._LocalPins(); W=1980
T.TAPS.append(N._pin_btn_rect(W).center); N._touch_taps(lp,W); print("open",N._PIN_UI["open"])
T.TAPS.append(N._pin_rects(W)[6][1].center); N._touch_taps(lp,W); print("sent",lp.pins)
