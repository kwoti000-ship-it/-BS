import os
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080))
import brawl as B
B._loading_screen(screen,[("글꼴 준비",lambda:None),("효과",lambda:None)],0.6)
pygame.image.save(screen,'/tmp/load.png')
ev=[pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,mod=0,unicode='',scancode=0)]
import threading
pygame.event.post(ev[0])
B._patchnotes_screen(screen,pygame.font.Font(None,24))
B._draw_main_menu(screen,False); pygame.image.save(screen,'/tmp/menu.png')
print("ok")
