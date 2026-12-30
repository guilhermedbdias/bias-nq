src=open("lvn_nq.pine").read()
i=src.index("// Perfil: volume de cada vela"); j=src.index("f_dia(int t) =>")
F=src[i:j].replace("f_perfil(float base, float st, int qual) =>","f_perfil(array<float> H, array<float> W, array<float> V, float base, float st, int qual, int ps) =>").replace("        i += 2\n    array<float> p","        i += ps\n    array<float> p").replace("for k = 0 to N - 1\n        s += d.get(k)","for k = 0 to N - 1\n        s += d.get(k)")
import re
F="\n".join(l for l in F.split("\n") if not l.startswith("//"))
t='''//@version=6
indicator("teste lvn", overlay = true)
string NY = "America/New_York"
int N = 240
float SG = 4.8
int PERTO = 3
f_min(int t) => (hour(t, NY) * 60 + minute(t, NY) + 360) % 1440
[qh, ql, qv] = request.security_lower_tf("CME_MINI:NQ1!", "1", [high, low, volume])
[mh, ml, mv] = request.security_lower_tf("CME_MINI:MNQ1!", "1", [high, low, volume])
var array<float> H = array.new<float>()
var array<float> W = array.new<float>()
var array<float> V = array.new<float>()
var array<float> H2 = array.new<float>()
var array<float> W2 = array.new<float>()
var array<float> V2 = array.new<float>()
'''+F+'''
f_v(array<float> p, float m) =>
    [a, b, c, d] = f_vales(f_alisa(p), m)
    a
f_s(array<float> a, array<float> b) =>
    array<float> r = a.copy()
    for k = 0 to N - 1
        r.set(k, a.get(k) + b.get(k))
    r
var array<float> R = array.new<float>(24, 0.0)
f_m(int i, float v) => R.set(i, R.get(i) + v)
var int nd = 0
int x = f_min(time)
if x < nz(x[1], 9999)
    if H.size() >= 1000 and H2.size() >= 1000 and time >= last_bar_time - 80 * 86400000
        float lo = W.min()
        float st = (H.max() - lo) / N
        nd += 1
        array<float> a0 = f_perfil(H, W, V, lo, st, 0, 2)
        array<float> a1 = f_perfil(H, W, V, lo, st, 1, 2)
        array<float> t0 = f_perfil(H, W, V, lo, st, 0, 3)
        array<float> t1 = f_perfil(H, W, V, lo, st, 1, 3)
        array<float> t2 = f_perfil(H, W, V, lo, st, 2, 3)
        array<float> mm = f_perfil(H2, W2, V2, lo, st, 0, 1)
        array<float> pt = f_s(a0, a1)
        array<float> p2 = f_s(t0, t1)
        for g = 0 to 2
            float pf = g == 0 ? 0.25 : g == 1 ? 0.3 : 0.4
            array<int> T  = f_v(pt, pf)
            array<int> A0 = f_v(a0, pf * 0.6)
            array<int> A1 = f_v(a1, pf * 0.6)
            array<int> Q  = f_v(mm, pf * 0.6)
            for c in T
                bool cf = f_tem(A0, c) and f_tem(A1, c)
                f_m(g * 8 + (cf ? 0 : 2), 1)
                f_m(g * 8 + (cf ? 1 : 3), f_tem(Q, c) ? 1 : 0)
            array<int> U  = f_v(p2, pf)
            array<int> B0 = f_v(t0, pf * 0.6)
            array<int> B1 = f_v(t1, pf * 0.6)
            array<int> B2 = f_v(t2, pf * 0.6)
            for c in U
                bool cf = f_tem(B0, c) and f_tem(B1, c)
                f_m(g * 8 + (cf ? 4 : 6), 1)
                f_m(g * 8 + (cf ? 5 : 7), f_tem(B2, c) ? 1 : 0)
    H.clear()
    W.clear()
    V.clear()
    H2.clear()
    W2.clear()
    V2.clear()
if barstate.isconfirmed and time >= last_bar_time - 82 * 86400000
    H.concat(qh)
    W.concat(ql)
    V.concat(qv)
    H2.concat(mh)
    W2.concat(ml)
    V2.concat(mv)
plot(nd, "dias")
'''+"\n".join(f'plot(R.get({i}), "r{i}")' for i in range(24))+"\n"
open("t3.pine","w").write(t)
