# -*- coding: utf-8 -*-
# V115: 온라인 변칙전 (방 모드 7번째 = comp 6)
rep("NETPLAY.ONLINE_MOD[0] = 0 if online_sess.comp in (3, 4, 5) else online_sess.comp", "NETPLAY.ONLINE_MOD[0] = 0 if online_sess.comp >= 3 else online_sess.comp")
rep("online_sess.n >= 3 and online_sess.comp not in (3, 4, 5)", "online_sess.n >= 3 and online_sess.comp not in (3, 4, 5, 6)")
rep("                competitive_lineups, competitive_loadouts = _mirror_lineups(_need)\n                _MIRROR[0] = _need\n", "                competitive_lineups, competitive_loadouts = _mirror_lineups(_need)\n                _MIRROR[0] = _need\n            if online_sess is not None and online_sess.comp == 6:      # 규칙도 방 시드로 뽑아서 두 기기가 같음\n                _RL[0] = _rl_draw2()\n")
