# -*- coding: utf-8 -*-
# 3D 그림이 생긴 캐릭터는 예전 2D 몸통 그림(원·모자·눈 등)을 지우고, 상태 표시(게이지·장판·버프 고리)만 남김
import ast as _ast, re as _re2


def _strip_bodies(src, names):
    lines = src.split("\n")
    i0 = next(i for i, l in enumerate(lines) if l == "    def draw(self, surf):" and "'slasher'" in lines[i + 1])
    i1 = next(i for i in range(i0 + 1, len(lines)) if lines[i].startswith("    def "))
    fn = _ast.parse("\n".join(l[4:] for l in lines[i0:i1])).body[0]
    OK = {"pos", "radius", "vel", "team", "alive", "world", "_aim_d", "archetype", "aim"}
    drop = []

    def state(node, taint):
        for n in _ast.walk(node):
            if isinstance(n, _ast.Name) and n.id in taint:
                return True
            if isinstance(n, _ast.Attribute) and isinstance(n.value, _ast.Name) and n.value.id == "self" and n.attr not in OK:
                return True
            if isinstance(n, _ast.Attribute) and isinstance(n.value, _ast.Attribute) and n.value.attr == "world" and n.attr != "time":
                return True
            if isinstance(n, _ast.Call) and getattr(n.func, "id", "") == "getattr":
                k = n.args[1].value if isinstance(n.args[1], _ast.Constant) else None
                if k not in OK:
                    return True
        return False

    for st in fn.body:
        if not isinstance(st, _ast.If):
            continue
        t = _ast.unparse(st.test)
        m = _re2.fullmatch(r"self\.alive and self\.archetype == '(\w+)'", t)
        if not m or m.group(1) not in names:
            continue
        taint = set()
        todo = list(st.body)
        while todo:                                  # '평소 모습' 을 그리는 else 쪽도 함께
            s = todo.pop(0)
            if isinstance(s, _ast.If):
                todo += [q for q in s.orelse]
                continue
            if isinstance(s, _ast.Assign):
                if state(s.value, taint):
                    for tg in s.targets:
                        taint |= {n.id for n in _ast.walk(tg) if isinstance(n, _ast.Name)}
                continue
            if isinstance(s, _ast.Expr) and "pygame.draw" in _ast.unparse(s) and not state(s, taint):
                drop.append((s.lineno, s.end_lineno))
            elif isinstance(s, _ast.Expr) and _re2.match(r"_\w+\(surf", _ast.unparse(s)) and not state(s, taint):
                drop.append((s.lineno, s.end_lineno))
            elif isinstance(s, _ast.For) and not state(s, taint):
                drop.append((s.lineno, s.end_lineno))
    for a, b in drop:
        ind = _re2.match(r" *", lines[i0 + a - 1]).group(0)
        lines[i0 + a - 1] = ind + "pass"
        for j in range(a, b):
            lines[i0 + j] = ""
    return "\n".join(lines), len(drop)


_hn = set(_re2.findall(r'^_HERO_FX\.update\((\{.*\})\)$', src, _re2.M))
_hn = {k for d in _hn for k in _ast.literal_eval(d)}
src, _nd = _strip_bodies(src, _hn)
assert _nd > 40, _nd
