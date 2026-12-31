# -*- coding: utf-8 -*-
"""Next-move tables from labeled texts: unigram, transitions, first/last move, sentence length by move; JS distance between texts.
usage: move_stats.py <labels.json> [prefix-filter]   e.g. move_stats.py luo-moves-v1.json  |  move_stats.py compare-moves-v1.json AI-"""
import json, io, sys, math, collections
MOVES = ["判断", "举例", "解释原因", "让步", "转折", "反问", "提问", "自嘲认错", "攻击讽刺", "跑题插话", "拉回主线", "铺垫背景", "呼应读者", "感叹情绪"]
def tables(seqs, lens=None):
    uni = collections.Counter(); bi = collections.Counter(); first = collections.Counter(); last = collections.Counter(); L = collections.defaultdict(list)
    for si, s in enumerate(seqs):
        s = [m for m in s if m in MOVES]
        if not s: continue
        uni.update(s); first[s[0]] += 1; last[s[-1]] += 1
        for a, b in zip(s, s[1:]): bi[(a, b)] += 1
        if lens:
            for m, l in zip(s, lens[si]): L[m].append(l)
    return uni, bi, first, last, L
def dist(c): t = sum(c.values()) or 1; return {k: v / t for k, v in c.items()}
def js(p, q, keys):
    def kl(a, b): return sum(a.get(k, 0) * math.log((a.get(k, 0) + 1e-9) / (b.get(k, 0) + 1e-9)) for k in keys if a.get(k, 0) > 0)
    m = {k: (p.get(k, 0) + q.get(k, 0)) / 2 for k in keys}; return round((kl(p, m) + kl(q, m)) / 2, 3)
def profile(d, pref=None):
    seqs, lens = [], []
    for k, v in d.items():
        if pref and not k.startswith(pref): continue
        seqs.append(v["moves"]); lens.append([len(s) for s in v["sents"]])
    return tables(seqs, lens), len(seqs)
if __name__ == "__main__":
    d = json.load(io.open(sys.argv[1], encoding="utf-8")); pref = sys.argv[2] if len(sys.argv) > 2 else None
    (uni, bi, first, last, L), n = profile(d, pref)
    tot = sum(uni.values()); print("texts", n, "| sentences", tot, "| unlabeled ?", sum(v["moves"].count("?") for k, v in d.items() if not pref or k.startswith(pref)))
    print("\nmove share (%):"); [print("  %-6s %5.1f  mean len %4.1f" % (m, 100 * uni[m] / tot, (sum(L[m]) / len(L[m])) if L[m] else 0)) for m in MOVES if uni[m]]
    print("\nfirst move (%):", {m: round(100 * c / sum(first.values()), 1) for m, c in first.most_common(5)})
    print("last move (%): ", {m: round(100 * c / sum(last.values()), 1) for m, c in last.most_common(5)})
    print("\ntop transitions (after X comes Y, % of X):")
    for a in MOVES:
        row = {b: c for (x, b), c in bi.items() if x == a}; t = sum(row.values())
        if t >= 20: print("  %-6s -> " % a + ", ".join("%s %.0f%%" % (b, 100 * c / t) for b, c in sorted(row.items(), key=lambda x: -x[1])[:4]))
