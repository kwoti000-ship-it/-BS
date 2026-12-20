import os
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); scr=pygame.display.set_mode((1400,520))
import netplay as N
scr.fill((60,110,70))
for i in range(7):
    for row,age in enumerate((0.12,0.9)):
        N._draw_bubble(scr,i,100+i*190,230+row*250,age,0.9)
pygame.image.save(scr,'/tmp/pinart.png')
# 메뉴용 작은 아이콘
scr.fill((20,26,60))
for i in range(7): N.draw_pin_icon(scr,i,80+i*110,100,74,t=0.5)
pygame.image.save(scr,'/tmp/pinart2.png')
print('ok')
