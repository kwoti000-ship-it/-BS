import os
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080))
import brawl as B, time
B._UPD["info"]={"build":43,"notes":"v43 업데이트"}
print("outdated",B._outdated())
ui=B._ui_for_screen()
for i in range(30):
    B._draw_main_menu(screen,False); time.sleep(0.01)
pygame.image.save(screen,'/tmp/upd.png')
p,b1,b2=B._upd_rects(); print(B._lobby_hit(b2.center), B._UPD["dismissed"])
print(B._lobby_hit((100,100)) is not None)
