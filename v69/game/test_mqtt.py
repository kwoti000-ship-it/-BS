import sys, time, threading
import netplay as N
HOST,PORT="127.0.0.1",18830
code="123456"
res={}
def host():
    tr=N.MqttTransport(HOST,PORT,code,"h"); assert tr.connect(5), "host connect"
    s=N.Session(tr,"h",code,seed=99,delay=6); res['h']=s
    t0=time.time()
    while not s.lobby_tick() and time.time()-t0<10: time.sleep(0.02)
def guest():
    time.sleep(0.8)
    tr=N.MqttTransport(HOST,PORT,code,"g"); assert tr.connect(5), "guest connect"
    s=N.Session(tr,"g",code); res['g']=s
    t0=time.time()
    while not s.lobby_tick() and time.time()-t0<10: time.sleep(0.02)
a=threading.Thread(target=host); b=threading.Thread(target=guest); a.start(); b.start(); a.join(); b.join()
h,g=res['h'],res['g']
print("started:",h.started,g.started,"seed on guest:",g.seed,"D:",g.D)
# 입력 교환 1초
t0=time.time(); n=0
while time.time()-t0<3:
    for s in (h,g):
        s.pump()
        if s.advance(n%128):
            s.local.pop(s.tick-40,None); s.tick+=1
    n+=1; time.sleep(0.016)
print("ticks h/g:",h.tick,g.tick,"rtt:",h.rtt and int(h.rtt))
h.close(); g.close(False)
