import os, random, time
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', BS_FORCE_FONT='1')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import touchui; touchui.FONT_BLACK=os.path.join(os.path.dirname(os.path.abspath(touchui.__file__)),'assets','kfont_black.otf')
import brawl as B
random.seed(3)
pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
for i in range(60): w.update(1/60)
w.damage_texts=[]
for i in range(200):
    w.damage_texts.append([B.vec2(900+random.uniform(-20,20),500), "-%d"%random.randint(30,300),(255,80,80),random.random()])
for i in range(30):
    w.damage_texts.append([B.vec2(1000,520), "퍼펙트!",(255,230,120),random.random()])
w.damage_texts.append([B.vec2(-300,500), "화면 밖 대사",(120,220,255),0.9])
w.damage_texts.append([B.vec2(1500,300), "각성",(220,160,255),0.9,{"border":True}])
screen.fill((30,40,60)); t0=time.perf_counter()
for k in range(30): w.draw_damage_texts()
print("ms/frame %.2f"%((time.perf_counter()-t0)/30*1000), len(w.damage_texts))
w.screen.fill((30,40,60)); w.draw_damage_texts(); pygame.image.save(w.screen,'/tmp/dmg.png')
print(w.screen is screen, w.screen.get_size(), getattr(w,'_cam_on',None), getattr(w,'_cam_rect',None))
w.screen.fill((30,40,60)); w.draw_damage_texts(); w._real_screen=w.screen; w.draw_subtitles(); pygame.image.save(w.screen,'/tmp/sub.png')
