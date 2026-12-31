# -*- coding: utf-8 -*-
"""DeAI 2.0 ruler (2027-01-01): structural checks of one article: numbers count Chinese numerals too; stance is judged by concentration, not density;
sentence length has a ceiling. Pure code."""
import re, statistics as st, collections, math
ARABIC = r"\d+(?:[.,]\d+)*%?"
CN_RUN = r"[零〇一二两三四五六七八九十百千万亿]{2,}|[二两三四五六七八九十百千万亿](?=[万亿千百成倍元块刀美年月日天周时分秒个位人篇家台次份套])"
CN_SKIP = {"一下", "一起", "一直", "一样", "一点", "一些", "一切", "一旦", "一路", "一边", "一口", "一个", "一次", "一般", "一定", "一时", "一半", "第一", "十分", "万一", "千万", "一辈", "一会", "一阵", "一天", "一年", "一块", "一张", "一篇", "一句", "一行", "一台", "一家", "一回", "一遍", "一事"}
STANCE = r"我觉得|我认为|我看|我敢说|我不信|说白了|其实|就是说|根本|全是|纯属|别信|别听|别指望|我劝|我赌|我断定|我不同意|扯淡|骗你|掏你兜|割韭菜|睁眼说瞎话"
PARA_LEAD = r"^(首先|其次|再次|最后|总之|此外|另外|第[一二三四五六七八九十]|[0-9]+[、.．]|[一二三四五六七八九十]、)"
CLOSER = r"综上|总之|总而言之|总的来说|总结一下|最后想说|写在最后"
def cv(xs): return st.pstdev(xs) / st.mean(xs) if len(xs) > 1 and st.mean(xs) > 0 else 0.0
def count_numbers(t):
    n = len(re.findall(ARABIC, t))
    for m in re.finditer(CN_RUN, t):
        w = t[m.start():m.start() + 2]
        if w in CN_SKIP: continue
        n += 1
    return n
def features(t):
    t = t.replace("\r", "").strip()
    paras = [p.strip() for p in re.split(r"\n+", t) if p.strip()]
    sents = [s for s in re.split(r"(?<=[。！？])", t.replace("\n", "")) if len(s.strip()) > 1]
    L = [len(s) for s in sents] or [0]; n = max(len(t), 1)
    st_per_para = [len(re.findall(STANCE, p)) * 1000 / max(len(p), 1) for p in paras] or [0]
    st_total = len(re.findall(STANCE, t)); top = max(len(re.findall(STANCE, p)) for p in paras) if paras else 0
    comma_only = sum(1 for p in paras if len(p) > 120 and "。" not in p[:-1])
    return {"chars": n, "paras": len(paras), "sents": len(sents), "sent_mean": round(st.mean(L), 1), "sent_cv": round(cv(L), 2), "sent_max": max(L),
            "numbers": count_numbers(t), "numbers_k": round(count_numbers(t) * 1000 / n, 1),
            "stance_total": st_total, "stance_top_para": top, "stance_cv": round(cv(st_per_para), 2) if len(paras) > 1 else 0,
            "para_lead": sum(1 for p in paras if re.match(PARA_LEAD, p)), "closer": len(re.findall(CLOSER, t)),
            "heading_like": sum(1 for p in paras if len(p) <= 20 and not re.search(r"[。！？，]$", p)), "comma_only_paras": comma_only,
            "quote": len(re.findall(r"[“「]", t)), "digits_k": round(len(re.findall(r"\d", t)) * 1000 / n, 1)}
def misses(f):
    m = []
    if f["numbers"] > 8: m.append("全文数字 %d 个（含汉字数字）要 ≤8" % f["numbers"])
    if not (1200 <= f["chars"] <= 3200): m.append("篇幅 %d 字 要 1200 到 3200" % f["chars"])
    if f["para_lead"] or f["heading_like"]: m.append("有编号段首 %d 处、小标题样的短行 %d 处 要 0" % (f["para_lead"], f["heading_like"]))
    if f["closer"]: m.append("有收尾套话 %d 处 要 0" % f["closer"])
    if not (28 <= f["sent_mean"] <= 55): m.append("句子均长 %.1f 要 28 到 55" % f["sent_mean"])
    if f["sent_cv"] < 0.5: m.append("句长变化系数 %.2f 要 ≥0.5" % f["sent_cv"])
    if f["comma_only_paras"]: m.append("有 %d 段一百多字只用逗号不用句号 要 0" % f["comma_only_paras"])
    if f["stance_top_para"] < 3: m.append("最狠的一段只有 %d 个判断词 要有一段 ≥3（咬死一个判断）" % f["stance_top_para"])
    if f["stance_cv"] < 0.8 and f["paras"] > 3: m.append("判断词撒得太匀（段间变化系数 %.2f 要 ≥0.8）" % f["stance_cv"])
    return m

BANDS = {"判断": (15, 28), "举例": (0, 25), "转折让步": (5, 100), "解释原因": (8, 100), "攻击讽刺": (0, 3), "呼应读者": (0, 3), "自嘲认错": (1, 6), "铺垫背景": (8, 100)}
def move_gaps(moves):
    """Per-article move-share bands (2027-01-01 calibration: 15 vertical hot + 20 viral 10w+ + 10 pipeline AI articles + 60 fifty-sentence windows of the persona source).
    Single-article transition distance does not separate human from AI; these shares do: AI articles ran 举例 34% and 转折+让步 2%, human references 14-21% and 5-11%."""
    import collections
    mv = [m for m in moves if m and m != "?"]; n = max(len(mv), 1); c = collections.Counter(mv)
    pct = lambda *ms: 100 * sum(c.get(m, 0) for m in ms) / n
    val = {"判断": pct("判断"), "举例": pct("举例"), "转折让步": pct("转折", "让步"), "解释原因": pct("解释原因"), "攻击讽刺": pct("攻击讽刺"), "呼应读者": pct("呼应读者"), "自嘲认错": pct("自嘲认错"), "铺垫背景": pct("铺垫背景")}
    gaps = ["%s %.0f%% 要 %s" % (k, v, ("≤%d" % BANDS[k][1]) if BANDS[k][0] == 0 else ("≥%d" % BANDS[k][0]) if BANDS[k][1] == 100 else "%d 到 %d" % BANDS[k]) for k, v in val.items() if not (BANDS[k][0] <= v <= BANDS[k][1])]
    if mv and mv[-1] in ("呼应读者", "感叹情绪"): gaps.append("最后一句是「%s」 收尾要停在判断 解释原因或转折上" % mv[-1])
    return val, gaps
if __name__ == "__main__":
    import sys, io as _io, json as _json
    t = _io.open(sys.argv[1], encoding="utf-8").read(); f = features(t)
    print(_json.dumps({"features": f, "misses": misses(f)}, ensure_ascii=False, indent=1))
