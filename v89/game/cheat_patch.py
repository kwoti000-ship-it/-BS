# -*- coding: utf-8 -*-
# 치트·새 방 알람 연결 (hunter_patch 뒤)
rep('if __name__ == "__main__":', r'''_ch_prev_take = Player.take_damage
def _ch_take(self, dmg, attacker):
    if self.team in getattr(self.world, 'net_god', ()):
        return 0.0
    return _ch_prev_take(self, dmg, attacker)
Player.take_damage = _ch_take

_ch_prev_update = World.update
def _ch_update(self, *a, **k):
    if NETPLAY is not None:
        NETPLAY.cheat_offline(self)
    return _ch_prev_update(self, *a, **k)
World.update = _ch_update

if __name__ in ("__main__", "brawl") and NETPLAY is not None and os.environ.get("SDL_VIDEODRIVER") != "dummy":
    NETPLAY.install_global()

if __name__ == "__main__":''')
