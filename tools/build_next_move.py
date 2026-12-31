# -*- coding: utf-8 -*-
"""Four next-move tables side by side (his monologues, our AI articles, 10w+ viral, vertical hot) + the rewrites, and JS distances.
usage: build_next_move.py luo-moves-v1.json compare-moves-v1.json"""
import json, io, sys, collections
sys.path.insert(0, "."); from move_stats import MOVES, tables, dist, js, profile
luo = json.load(io.open(sys.argv[1], encoding="utf-8")); cmp = json.load(io.open(sys.argv[2], encoding="utf-8"))
def prof(d, pref=None):
    (uni, bi, first, last, L), n = profile(d, pref); return {"n": n, "uni": dist(uni), "bi": dist(bi), "first": dist(first), "last": dist(last), "sents": sum(uni.values()), "L": {m: (sum(L[m]) / len(L[m]) if L[m] else 0) for m in MOVES}}
P = {"他": prof(luo), "AI文": prof(cmp, "AI-"), "爆文": prof(cmp, "VIRAL-"), "赛道热文": prof(cmp, "VERT-"), "改稿SOUL": prof(cmp, "V2SUN-"), "改稿老罗v0.1": prof(cmp, "V2PER-")}
print("%-10s " % "动作占比%" + " ".join("%9s" % k for k in P)); 
for m in MOVES: print("%-10s " % m + " ".join("%9.1f" % (100 * P[k]["uni"].get(m, 0)) for k in P))
print("\n%-10s " % "句数" + " ".join("%9d" % P[k]["sents"] for k in P))
print("\n开口第一句:"); [print("  %-12s %s" % (k, {m: round(100 * v) for m, v in sorted(P[k]["first"].items(), key=lambda x: -x[1])[:3]})) for k in P]
print("收尾最后一句:"); [print("  %-12s %s" % (k, {m: round(100 * v) for m, v in sorted(P[k]["last"].items(), key=lambda x: -x[1])[:3]})) for k in P]
keys = [(a, b) for a in MOVES for b in MOVES]
print("\n转移分布 JS 距离（越小越像他）:"); [print("  他 vs %-10s %.3f" % (k, js(P["他"]["bi"], P[k]["bi"], keys))) for k in P if k != "他"]
print("  AI文 vs 爆文  %.3f | AI文 vs 赛道热文 %.3f | 爆文 vs 赛道热文 %.3f" % (js(P["AI文"]["bi"], P["爆文"]["bi"], keys), js(P["AI文"]["bi"], P["赛道热文"]["bi"], keys), js(P["爆文"]["bi"], P["赛道热文"]["bi"], keys)))
print("\n他的转移表（X 之后接什么，占 X 的 %）:")
bi = P["他"]["bi"]; uni = P["他"]["uni"]
for a in MOVES:
    row = {b: v for (x, b), v in bi.items() if x == a}; t = sum(row.values())
    if t > 0.01: print("  %-6s -> " % a + ", ".join("%s %.0f" % (b, 100 * v / t) for b, v in sorted(row.items(), key=lambda x: -x[1])[:4]))
print("\n同一动作 AI 文接什么（对照）:")
bi2 = P["AI文"]["bi"]
for a in ("判断", "举例", "解释原因", "铺垫背景"):
    row = {b: v for (x, b), v in bi2.items() if x == a}; t = sum(row.values())
    if t > 0.01: print("  %-6s -> " % a + ", ".join("%s %.0f" % (b, 100 * v / t) for b, v in sorted(row.items(), key=lambda x: -x[1])[:4]))
json.dump({k: {"uni": v["uni"], "first": v["first"], "last": v["last"], "bi": {"%s>%s" % kk: vv for kk, vv in v["bi"].items()}, "n": v["n"], "sents": v["sents"]} for k, v in P.items()}, io.open("next-move-tables-v1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
