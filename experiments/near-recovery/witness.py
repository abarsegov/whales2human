"""Run the pinned row and scoring functions on controlled post-detection marks."""
import ast
from math import atan2, cos, degrees, radians, sin
from types import SimpleNamespace

import numpy as np
from sources import blob


def functions():
    # Only the inspected definitions and constants in the pinned, hash-checked
    # files. Skip imports, sound loading, CLI code and the Numba decorator.
    env = {"np":np}
    defs = {"peak","link","rows","two","echo","pairs"}
    assignments = {"FS","NFFT","LAGS","KEEP","Q","TOL","CLEAN"}
    selected = []
    for node in ast.parse(blob("voices.py")).body:
        if isinstance(node,ast.FunctionDef) and node.name in defs:
            node.decorator_list = []
            selected.append(node)
        if isinstance(node,ast.Assign):
            target = node.targets[0]
            start = target.elts[0] if isinstance(target,ast.Tuple) else target
            if isinstance(start,ast.Name) and start.id in assignments:
                selected.append(node)
    plant = {node.name:node for node in ast.parse(blob("plants.py")).body
             if isinstance(node,ast.FunctionDef)}
    selected.extend([plant["angle"],plant["found"]])
    exec(compile(ast.Module(body=selected,type_ignores=[]),"pinned_rows","exec"),env)
    v = SimpleNamespace(**{n:env[n] for n in defs|{"Q","angle","found"}})
    ok, = [node.value for node in ast.walk(plant["plant_one"]) if isinstance(node,ast.Assign)
           and isinstance(node.targets[0],ast.Name) and node.targets[0].id=="ok"]
    expr = compile(ast.Expression(body=ok),"pinned_plant_ok","eval")

    def succeeds(some,i,j):
        return eval(expr,{"voices":v,"some":some,"i":i,"j":j})
    return v,succeeds


def vector(theta):
    return [cos(radians(theta)),sin(radians(theta)),0.]


def direction(angles):
    return degrees(atan2(sum(sin(radians(x)) for x in angles),
                         sum(cos(radians(x)) for x in angles)))


def demo(v,succeeds,label,angles,remove):
    t1 = 1 + .110*np.arange(7)
    t2 = 1.910 + .170*np.arange(7)
    u1,u2 = np.array([vector(0)]*7),np.array(list(map(vector,angles)))
    original = v.angle({"alone":{"u":u1}},{"alone":{"u":u2}})
    assert original < 4 and abs(original-direction(angles)) < 1e-9
    c = np.ones((14,len(v.Q)))
    c[:7,np.argmin(abs(v.Q-3))] = 9
    c[7:,np.argmin(abs(v.Q-4))] = 9
    raw = dict(t=np.r_[t1,t2],u=np.vstack((u1,u2)),snr=np.repeat([19,28],7),c=c)
    answers = []
    for drop in (None,remove):
        keep = np.ones(14,bool)
        if drop is not None:
            keep[7+drop] = False
        rows = v.rows({k:a[keep] for k,a in raw.items()})
        i,j = v.found(rows,t1),v.found(rows,t2)
        assert (i,j)==(0,1) and len(rows)==2
        planted = bool(succeeds(rows,i,j))
        diff = degrees(np.arccos(np.clip(rows[j]["way"]@rows[i]["way"],-1,1)))
        lag = rows[j]["t"][0]-rows[i]["t"][0]
        accepted = (i,j) in v.pairs(rows)
        near = direction([a for k,a in enumerate(angles) if k != drop])
        expected = (910 + (170 if drop==0 else 0))/1000
        assert abs(near-diff) < 1e-9 and abs(expected-lag)<1e-9
        assert planted and accepted == (near<4)
        if drop is None:
            assert accepted and lag < 1
        print(label,"all" if drop is None else f"drop-{drop+1}",
              f"{original:.6f}",f"{diff:.6f}",f"{lag:.3f}",int(planted),int(accepted),
              ("early" if lag < 1 else "later") if accepted else "out")
        answers.append((planted,accepted,lag<1))
    return answers[-1]


if __name__ == "__main__":
    v,succeeds = functions()
    print("fixture marks angle-in angle-out lag-out plant-ok pairs-ok measured-bin")
    first = demo(v,succeeds,"angle",[4.2]*6+[1.4],6)
    second = demo(v,succeeds,"time",[3.6]*7,0)
    print("plant success but outside field gate",first == (True,False,True))
    print("plant success but outside planted second",second == (True,True,False))
