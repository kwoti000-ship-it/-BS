import os, sys, time
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', BS_FORCE_FONT='1')
import pygame; pygame.init(); scr=pygame.display.set_mode((1980,1080))
import rating as R, netplay as N
bg=pygame.Surface((1980,1080)); bg.fill((10,14,30))
for ti in (2,10,18,26):
    sess=N._FS(); sess.pid=0; sess.n=2; sess.opp_pid=0xA1B2
    lo=R.TIERS[ti][1]; hi=R.tier_hi(ti); sess.fake_my_rating=sess.fake_opp_rating=(lo+(hi or lo+300))//2
    w=N._FS(); w.players=[N._FP(0,300,540,"wasd"),N._FP(1,1600,540,"arrows")]
    scr.blit(bg,(0,0)); N.draw_matchup(sess,w,scr,2.2,3.6); pygame.image.save(scr,'/tmp/prev%d.png'%ti)
print("ok")
