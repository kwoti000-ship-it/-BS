import os, sys, time, threading
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame
pygame.init(); screen = pygame.display.set_mode((1980, 1080)); font = pygame.font.Font(None, 24)
import netplay as N
hub = N.LoopbackHub()
N.probe_brokers = lambda *a, **k: ([0], {0: 0.01})
class FakeTr(N.LoopbackTransport):
    def __init__(self, host, port, code, my_id):
        hub.boxes[my_id] = []
        super().__init__(hub, my_id)
N.MqttTransport = FakeTr
class FakeDir(N.RoomDir):
    def start(self): 
        self.rooms = {"123456": {"t": "초보 환영방", "m": 1, "n": 1, "x": 2, "ts": time.time(), "seen": time.time()},
                      "456789": {"t": "고수만 오세요", "m": 0, "n": 2, "x": 2, "ts": time.time()-1, "seen": time.time()}}
        return True
    def publish(self, *a): pass
    def clear(self): self.my_code = None
    def list(self): return [(k, dict(v, seen=time.time())) for k, v in self.rooms.items()]
    def stop(self): pass
N.RoomDir = FakeDir
shots = {}
of = pygame.display.flip
def post_click(x, y): pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(x, y), button=1))
def snap(n): pygame.image.save(screen, f'/tmp/lb_{n}.png')
def drv():
    time.sleep(0.5); snap('menu')
    post_click(990, 570); time.sleep(0.6); snap('list')          # 열린 방 목록
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0, unicode='', scancode=0)); time.sleep(0.4)
    post_click(990, 365); time.sleep(1.2); snap('room_host')     # 방 만들기
    post_click(1290, 290); time.sleep(0.5); snap('title')        # 제목 변경
    post_click(990 - 600 + 405 + 100, 520 + 40); time.sleep(0.3)
    post_click(990 + 160, 750); time.sleep(0.5)                  # 확인
    post_click(990 + 200, 520); time.sleep(0.5); snap('room_comp')   # 경쟁전
    post_click(990, 915); time.sleep(0.5); snap('room_ready')
    pygame.event.post(pygame.event.Event(pygame.QUIT)); 
threading.Thread(target=drv, daemon=True).start()
r = N.lobby(screen, font)
print("returned", r)
