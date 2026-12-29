"""_of=pygame.display.flip; _t0=[None]; _n=[0]
def _fl():
    if _t0[0] is None and holder.get('s') is not None and holder['s'].started: _t0[0]=time.time()
    if _t0[0] is not None and role=='h':
        dt=time.time()-_t0[0]
        for k in ((1.5,6.0,8.0,14.0) if os.environ.get('COMP') not in ('7','8') else (1.9,6.0,10.0,16.0)):
            if dt>=k and _n[0]==((1.5,6.0,8.0,14.0) if os.environ.get('COMP') not in ('7','8') else (1.9,6.0,10.0,16.0)).index(k):
                pygame.image.save(pygame.display.get_surface(),'/tmp/intro%d.png'%_n[0]); _n[0]+=1
    _of()
pygame.display.flip=_fl
if os.environ.get('TT'): brawl._PG[0]={'ac':{'done':['tower15' if role=='h' else 'kill1000'],'title':'tower15' if role=='h' else 'kill1000','n':{}},'mi':{'dust':0,'own':['none','gold','bolt'],'use':'gold' if role=='h' else 'bolt','town':['none','rainbow','heart'],'tuse':'rainbow' if role=='h' else 'heart'}}
if os.environ.get('CM'): brawl._CO_MODE={os.environ['CM']:brawl._CO_MODE[os.environ['CM']]}
if os.environ.get('RSL'): brawl._rs_scale=lambda i: (float(os.environ['RSL']),1.0,1.0)
if os.environ.get('RHP'): brawl._RD_LV['norm']=('보통',float(os.environ['RHP']),1.15,45,6)
brawl.main() 전체 경로(로비 'O' -> 온라인 듀얼 -> 매치 루프)를 두 프로세스로 돌려 해시 비교."""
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
    def send(s,p,reliable=False,*a,**k): s.sock.sendall(struct.pack('<H',len(p))+p)
    def poll(s):
        o=[]
        try:
            while True: o.append((N.HOST_ID if role=='g' else 'g00000001', s.q.get_nowait()))
        except queue.Empty: return o
    def close(s): pass
holder={}
ROUND=[0]
def fake_lobby(screen,font,**kw):
    ROUND[0]+=1
    if kw.get('sess_in') is not None:
        sess=kw['sess_in']
        if role=='h': sess.host_ready=True; sess.m_dirty=True
        else: sess.my_ready=True
        t=time.time()
        while not sess.lobby_tick():
            time.sleep(0.01)
            if role!='h': sess.my_ready=True
            assert time.time()-t<20,'rematch timeout'
        print('REMATCH',ROUND[0],'epoch',sess.epoch,'seed',sess.seed,flush=True)
        if os.environ.get('COMP') in ('7','8'): threading.Thread(target=clicker,daemon=True).start()
        return sess
    if role=='h':
        srv=socket.socket(); srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); srv.bind(('127.0.0.1',PORT)); srv.listen(1)
        c,_=srv.accept()
    else:
        c=None
        for _ in range(100):
            try: c=socket.create_connection(('127.0.0.1',PORT)); break
            except OSError: time.sleep(0.1)
    sess=N.Session(SockTr(c),N.HOST_ID if role=='h' else 'g00000001','123456',n=2,host=(role=='h'),seed=4242)
    if role=='h': sess.comp=int(os.environ.get('COMP','0')); sess.host_ready=True; sess.m_dirty=True
    else: sess.my_ready=True
    while not sess.lobby_tick():
        time.sleep(0.01)
        if role!='h': sess.my_ready=True          # 방 설정이 늦게 오면 준비가 풀림 → 다시 준비
    holder['s']=sess
    return sess
N.lobby=fake_lobby
rng=random.Random(11 if role=='h' else 12); cur=[0]
def lb(*a, **k):
    if rng.random()<0.05: cur[0]=rng.randrange(0,128)
    return cur[0]
N.local_bits=lb
def dump():
    time.sleep(4.5)
    while holder.get('s') is None: time.sleep(0.05)          # 컴퓨터가 바쁘면 늦게 시작함
    time.sleep(secs)
    s=holder.get('s')
    print('COS',N.OPP_COS,[(v[2],len(v[1])) for v in brawl._TR_S.values()],flush=True); json.dump({'hashes':{str(k):v for k,v in s.hashes.items()},'tick':s.tick,'desync':s.desync_at},open(out,'w'))
    os._exit(0)
threading.Thread(target=dump,daemon=True).start()
def poster():
    time.sleep(4.5)
    while ROUND[0]==0:
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_o,mod=0,unicode='o',scancode=0)); time.sleep(1.5)
threading.Thread(target=poster,daemon=True).start()
def clicker():
    while holder.get('s') is None: time.sleep(0.05)
    time.sleep(1.2 if role=='h' else 2.2)
    for x,y in ((((1590,295),) if os.environ.get('VS') else ((1370,295),) if os.environ.get('SVD') else ((1150,295),) if os.environ.get('RSL') else ()) if role=='h' else ())+((200,560),(1640,940)):
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=(x+(320 if role=='g' and y<700 else 0),y))); time.sleep(0.4)
if os.environ.get('COMP') in ('7','8'): threading.Thread(target=clicker,daemon=True).start()
_of=pygame.display.flip; _t0=[None]; _n=[0]
def _fl():
    if _t0[0] is None and holder.get('s') is not None and holder['s'].started: _t0[0]=time.time()
    if _t0[0] is not None and role=='h':
        dt=time.time()-_t0[0]
        for k in ((1.5,6.0,8.0,14.0) if os.environ.get('COMP') not in ('7','8') else (1.9,6.0,10.0,16.0)):
            if dt>=k and _n[0]==((1.5,6.0,8.0,14.0) if os.environ.get('COMP') not in ('7','8') else (1.9,6.0,10.0,16.0)).index(k):
                pygame.image.save(pygame.display.get_surface(),'/tmp/intro%d.png'%_n[0]); _n[0]+=1
    _of()
pygame.display.flip=_fl
if os.environ.get('TT'): brawl._PG[0]={'ac':{'done':['tower15' if role=='h' else 'kill1000'],'title':'tower15' if role=='h' else 'kill1000','n':{}},'mi':{'dust':0,'own':['none','gold','bolt'],'use':'gold' if role=='h' else 'bolt','town':['none','rainbow','heart'],'tuse':'rainbow' if role=='h' else 'heart'}}
if os.environ.get('CM'): brawl._CO_MODE={os.environ['CM']:brawl._CO_MODE[os.environ['CM']]}
if os.environ.get('RSL'): brawl._rs_scale=lambda i: (float(os.environ['RSL']),1.0,1.0)
if os.environ.get('RHP'): brawl._RD_LV['norm']=('보통',float(os.environ['RHP']),1.15,45,6)
brawl.main()
