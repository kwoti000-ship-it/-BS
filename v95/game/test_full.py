"""brawl.main() 전체 경로(로비 'O' -> 온라인 듀얼 -> 매치 루프)를 두 프로세스로 돌려 해시 비교."""
import os, sys, socket, struct, threading, time, json, random, queue
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'; os.environ['BS_FORCE_FONT']='1'
role=sys.argv[1]; secs=float(sys.argv[2]); out=sys.argv[3]
import pygame
import touchui; touchui.install_early()
import brawl, netplay as N
PORT=47123
class SockTr:
    def __init__(s, sock): s.sock=sock; s.q=queue.Queue(); threading.Thread(target=s._rx,daemon=True).start()
    def _rx(s):
        buf=b''
        while True:
            d=s.sock.recv(65536)
            if not d: return
            buf+=d
            while len(buf)>=2:
                n=struct.unpack('<H',buf[:2])[0]
                if len(buf)<2+n: break
                s.q.put(buf[2:2+n]); buf=buf[2+n:]
    def connect(s,timeout=0): return True
    def send(s,p,reliable=False): s.sock.sendall(struct.pack('<H',len(p))+p)
    def poll(s):
        o=[]
        try:
            while True: o.append(s.q.get_nowait())
        except queue.Empty: return o
    def close(s): pass
holder={}
def fake_lobby(screen,font):
    if role=='h':
        srv=socket.socket(); srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); srv.bind(('127.0.0.1',PORT)); srv.listen(1)
        c,_=srv.accept()
    else:
        c=None
        for _ in range(100):
            try: c=socket.create_connection(('127.0.0.1',PORT)); break
            except OSError: time.sleep(0.1)
    sess=N.Session(SockTr(c),role,'123456',seed=4242,delay=7)
    while not sess.lobby_tick(): time.sleep(0.01)
    holder['s']=sess
    return sess
N.lobby=fake_lobby
rng=random.Random(11 if role=='h' else 12); cur=[0]
def lb():
    if rng.random()<0.05: cur[0]=rng.randrange(0,128)
    return cur[0]
N.local_bits=lb
def dump():
    time.sleep(secs)
    s=holder.get('s')
    json.dump({'hashes':{str(k):v for k,v in s.hashes.items()},'tick':s.tick,'desync':s.desync_at},open(out,'w'))
    os._exit(0)
threading.Thread(target=dump,daemon=True).start()
def poster():
    time.sleep(1.0)
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_o,mod=0,unicode='o',scancode=0))
threading.Thread(target=poster,daemon=True).start()
brawl.main()
