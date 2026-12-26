# -*- coding: utf-8 -*-
# V97: 티어 카드용 초상은 캐릭터만 — p._portrait 인 동안 체력바 · 수치 · 이름표 · 게이지를 버리는 판에 그린다
import re as _repo

_pa = src.index("    def _draw_orig(self, surf):\n")
_pb = src.index("\ndef _bs_view_team(world):", _pa)
_pbody = src[_pa:_pb]
_SINK = "if getattr(self, '_portrait', False):\n%s    base_surf = pygame.Surface((1, 1), pygame.SRCALPHA)\n"


def _sink_before(body, pat, cnt):
    n = [0]

    def f(m):
        n[0] += 1
        ind = m.group(1)
        return ind + _SINK % ind + m.group(0)
    body = _repo.sub(pat, f, body, flags=_repo.M)
    assert n[0] == cnt, (pat, n[0])
    return body


# 체력바 시작 지점 (캐릭터 종류별 10곳)
_pbody = _sink_before(_pbody, r'^( +)hp_ratio = max\(0\.0, min\(1\.0, getattr\(self, "display_hp"', 10)
# 공용 경로: 몸통을 합성하기 전엔 원래 판으로 되돌리고, 이름표부터 다시 버림
_o = "        if char_surf is not base_surf:\n"
assert _pbody.count(_o) == 1
_pbody = _pbody.replace(_o, "        base_surf = surf\n" + _o)
_pbody = _sink_before(_pbody, r'^( +)name_font = self\.world\.get_font\(15, True\)\n', 1)
src = src[:_pa] + _pbody + src[_pb:]

# 죽음의 창시자: 부위 체력바 · 머리 체력바 · 이름
rep("        # 부위별 체력바 (머리=노랑, 몸통=빨강, 꼬리=보라)\n", "        if getattr(self, '_portrait', False):\n            return\n        # 부위별 체력바 (머리=노랑, 몸통=빨강, 꼬리=보라)\n")
_da = src.index("    def _dc_draw_head(self, surf):\n")
_dh = src.index('        hp_ratio = max(0.0, min(1.0, getattr(self, "display_hp"', _da)
src = src[:_dh] + "        if getattr(self, '_portrait', False):\n            return\n" + src[_dh:]
# 초상에는 팀 표시 원 · 기본 회색 원을 빼고 캐릭터만
rep("        base_surf.blit(glow, (self.pos.x-glow_r-2, self.pos.y-glow_r-2))\n",
    "        if not getattr(self, '_portrait', False):\n            base_surf.blit(glow, (self.pos.x-glow_r-2, self.pos.y-glow_r-2))\n")
rep("        pygame.draw.circle(char_surf, arch_color, (cx, cy), int(self.radius+4), 2)\n",
    "        if not (getattr(self, '_portrait', False) and arch_color == (200, 200, 200)):\n            pygame.draw.circle(char_surf, arch_color, (cx, cy), int(self.radius+4), 2)\n")
