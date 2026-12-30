#!/usr/bin/env python3
"""dupcheck.py - catch helper-name collisions in noir.py (2026-12-30 09:29 run).

noir.py is one 17k-line module. A new scene that reuses a helper prefix (e.g. `_rk_static`) silently REPLACES the older helper for
every scene that calls it by name, so an old scene reused as a story location renders with the new scene's pieces. The SCENES dict
keeps the right sc_* object, but its helpers are looked up at call time.

    python3 engine/dupcheck.py                 # list every duplicated top-level def
    python3 engine/dupcheck.py scene1 scene2   # exit 2 if any of these scenes calls a helper redefined AFTER the scene

run.py DRY calls check() for the story's scenes and prints a LINT line per hit.
"""
import ast, collections, os, sys

NOIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "noir.py")


def _load():
    tree = ast.parse(open(NOIR).read())
    defs = collections.defaultdict(list); fns = {}; scenes = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            defs[node.name].append(node.lineno); fns.setdefault(node.name, []).append(node)
        elif isinstance(node, ast.Assign) and isinstance(node.value, ast.Name):
            t = node.targets[0]
            if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == "SCENES":
                key = t.slice.value if isinstance(t.slice, ast.Constant) else None
                if key: scenes[key] = (node.value.id, node.lineno)
    return defs, fns, scenes


def duplicates():
    defs, _, _ = _load()
    return {k: v for k, v in defs.items() if len(v) > 1}


def dup_globals():
    """Module-level names assigned more than once (caches like _XX_CACHE shared by two scenes = wrong backgrounds)."""
    d = collections.defaultdict(list)
    for node in ast.parse(open(NOIR).read()).body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id not in ("SCENES",): d[t.id].append(node.lineno)
    return {k: v for k, v in d.items() if len(v) > 1}


def check(scene_names):
    """Return [(scene, helper, lines)] where the scene (or a helper it calls, 3 levels deep) calls a name whose
    LAST definition comes after the scene's registration line, i.e. a later scene overwrote it."""
    defs, fns, scenes = _load(); dup = {k: v for k, v in defs.items() if len(v) > 1}; hits = []
    for sc in scene_names:
        if sc not in scenes: continue
        fname, reg = scenes[sc]
        # the function object SCENES holds is the last def of fname BEFORE the registration line
        cands = [n for n in fns.get(fname, []) if n.lineno < reg]
        if not cands: continue
        todo = [(cands[-1], reg, 0)]; seen = set()
        while todo:
            node, before, depth = todo.pop()
            for c in ast.walk(node):
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Name):
                    n = c.func.id
                    if n in dup and max(dup[n]) > before and (sc, n) not in seen:
                        seen.add((sc, n)); hits.append((sc, n, dup[n]))
                    if depth < 3 and n in fns and n.startswith("_") and n not in dup:
                        todo.append((fns[n][-1], before, depth + 1))
    return hits


if __name__ == "__main__":
    if len(sys.argv) == 1:
        dd = duplicates(); dg = dup_globals()
        for k, v in sorted(dd.items(), key=lambda kv: kv[1][0]): print("DUP def    %-16s lines %s" % (k, v))
        for k, v in sorted(dg.items(), key=lambda kv: kv[1][0]): print("DUP global %-16s lines %s" % (k, v))
        print("clean" if not (dd or dg) else "rename the earlier copies (suffix _v1/_V1 within their own section)")
        sys.exit(2 if (dd or dg) else 0)
    h = check(sys.argv[1:])
    for sc, n, ln in h: print("COLLISION scene %r calls %s, redefined later (lines %s): it renders with the newer helper" % (sc, n, ln))
    sys.exit(2 if h else 0)
