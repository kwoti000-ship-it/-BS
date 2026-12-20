import sys, time, threading, os, random
import netplay as N
HOST,PORT="127.0.0.1",18830
code="123456"; res={}
gid="g%08x"%random.getrandbits(32)
def host():
    tr=N.MqttTransport(HOST,PORT,code,N.HOST_ID); assert tr.connect(5)
    s=N.Session(tr,N.HOST_ID,code,n=2,host=True,seed=99); res["h"]=s; s.host_ready=True
    t0=time.time()
    while not s.lobby_tick() and time.time()-t0<20: time.sleep(0.02)
def guest():
    time.sleep(0.5)
    tr=N.MqttTransport(HOST,PORT,code,gid); assert tr.connect(5)
    s=N.Session(tr,gid,code,n=2,host=False); res["g"]=s; s.my_ready=True
    t0=time.time()
    while not s.lobby_tick() and time.time()-t0<20: time.sleep(0.02)
t0=time.time()
a=threading.Thread(target=host); b=threading.Thread(target=guest); a.start(); b.start(); a.join(); b.join()
h,g=res['h'],res['g']
print("handshake %.1fs started:"%(time.time()-t0),h.started,g.started,"D:",h.D,g.D,"seed",g.seed)
t0=time.time(); n=0; last=0
while time.time()-t0<4:
    for s in (h,g):
        s.pump()
        if s.advance(n%128):
            s.local.pop(s.tick-40,None)
            for p in s.remote: s.remote[p].pop(s.tick-40,None)
            s.tick+=1
    if time.time()-last>0.3:
        last=time.time(); h._tx(b"P",__import__("struct").pack("<d",last)); g._tx(b"P",__import__("struct").pack("<d",last))
    n+=1; time.sleep(0.016)
print("ticks h/g:",h.tick,g.tick,"path:",h.tr.path_name(),g.tr.path_name(),"rtt h:",h.rtt and int(h.rtt),"g:",g.rtt and int(g.rtt))
h.close(); g.close(False)
