# -*- coding: utf-8 -*-
# 치트·새 방 알람 연결 (hunter_patch 뒤)
rep('if __name__ == "__main__":', r'''_ch_prev_take = Player.take_damage
def _ch_take(self, dmg, attacker):
    if self.team in getattr(self.world, 'net_god', ()):
        return 0.0
    return _ch_prev_take(self, dmg, attacker)
Player.take_damage = _ch_take

_ch_prev_update = World.update
_CH_KEYS = (pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d, pygame.K_x)
def _ch_update(self, *a, **k):
    if NETPLAY is not None:
        NETPLAY.cheat_offline(self)
        if not getattr(self, '_online', False) and NETPLAY.CHEAT and self.human is not None and not getattr(self.human, 'net_ai', False):
            b0 = TOUCHUI.get_local_bits() if TOUCHUI is not None else 0
            bits = NETPLAY._cheat_bits(b0, self)
            if bits != b0:
                real = pygame.key.get_pressed
                held, mine = real(), NETPLAY.keys_from_bits(self, [bits])
                cfg = (getattr(self, 'key_config', None) or {}).get('p1', {})
                own = set(_CH_KEYS) | {cfg.get('blink', pygame.K_f), cfg.get('skill_q', pygame.K_q), cfg.get('skill_e', pygame.K_e)}
                class _K:
                    def __getitem__(s, key): return mine[key] if key in own else held[key]
                pygame.key.get_pressed = lambda: _K()
                try:
                    return _ch_prev_update(self, *a, **k)
                finally:
                    pygame.key.get_pressed = real
    return _ch_prev_update(self, *a, **k)
World.update = _ch_update

_ch_fx_prev = World.draw_skill_fx
def _ch_draw_fx(self):
    r = _ch_fx_prev(self)
    if NETPLAY is not None and NETPLAY.CHEAT:
        NETPLAY.cheat_overlay(self)
    return r
World.draw_skill_fx = _ch_draw_fx

if __name__ in ("__main__", "brawl") and NETPLAY is not None and os.environ.get("SDL_VIDEODRIVER") != "dummy":
    NETPLAY.install_global()

if __name__ == "__main__":''')
