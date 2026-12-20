import os
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080))
import brawl as B
n=[0]; of=pygame.display.flip
def fl():
    n[0]+=1
    if n[0]==60:
        pygame.image.save(screen,'/tmp/pn.png'); pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_ESCAPE,mod=0,unicode='',scancode=0))
    of()
pygame.display.flip=fl
B._patchnotes_screen(screen,pygame.font.Font(None,24))
