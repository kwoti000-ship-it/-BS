import os,sys,cProfile,pstats,time
sys.argv=['x','31','600']
os.environ['DRAW']='1'
cProfile.run(open('test_det.py').read(),'/tmp/prof.out')
p=pstats.Stats('/tmp/prof.out'); p.sort_stats('tottime').print_stats(14)
