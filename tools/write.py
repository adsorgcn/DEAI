# -*- coding: utf-8 -*-
"""DeAI 2.0 v0.3 (2027-01-01): write from a constant fact sheet with a persona; the ruler is the next-move table (his 01-01 rule:
上句知道下句). Each round: label the draft's sentences by discourse move (model perceives), compare the move shares and transitions
with the persona's table by JS distance (code decides), plus the structural checks of ruler_v02; feed the gaps back; up to 3 rounds.
env: DEAI2_SHEET (json), DEAI2_PERSONA (file), DEAI2_TAG, DEAI2_TABLE (next-move-tables-v1.json, key 他)   usage: deai2_v03.py <article_id>"""
import io, json, os, re, sys, time, math, collections, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruler import features, move_gaps
MODEL = os.environ.get("DEAI_MODEL", "z-ai/glm-5.3"); BASE = os.environ.get("DEAI_API_BASE", os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/"); KEY = os.environ.get("DEAI_API_KEY") or os.environ.get("OPENAI_API_KEY") or ""
MOVES = ["判断", "举例", "解释原因", "让步", "转折", "反问", "提问", "自嘲认错", "攻击讽刺", "跑题插话", "拉回主线", "铺垫背景", "呼应读者", "感叹情绪"]
def rd(p): return io.open(p, encoding="utf-8").read()
HERE = os.path.dirname(os.path.abspath(__file__)); INSTR = rd(os.path.join(HERE, "..", "WRITE.ilang.md")); PERSONA = rd(os.environ.get("DEAI_PERSONA", os.path.join(HERE, "..", "personas", "CROSSOVER.ilang.md"))); TAG = os.environ.get("DEAI2_TAG", "p3")
REF = None
def chat(system, user, temp=0.7, max_tokens=24000):
    payload = {"model": MODEL, "temperature": temp, "max_tokens": max_tokens, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=900) as r: d = json.loads(r.read().decode())
    ch = d["choices"][0]; return (ch["message"].get("content") or "").strip(), d.get("usage", {}), ch.get("finish_reason")
def lj(s):
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s.strip(), flags=re.S)
    try: return json.loads(s)
    except Exception: i, j = s.find("{"), s.rfind("}"); return json.loads(s[i:j + 1])
def sents(t): return [s.strip() for s in re.split(r"(?<=[。！？!?；])", t.replace("\n", "")) if len(s.strip()) > 1]
def label(text):
    ss = sents(text); lines = ["X|%d|%s" % (k, s) for k, s in enumerate(ss)]
    user = ("标签集合：" + "、".join(MOVES) + "\n每行格式 文本编号|句号|句子。对每一行输出一个标签。输出 JSON：{\"labels\":[{\"id\":\"X\",\"k\":句号,\"m\":\"标签\"}]}，行数和输入一致。\n\n" + "\n".join(lines))
    s, u, _ = chat("你是话语分析标注员。每句话只给一个动作标签，标签只能从给定集合里选。只输出 JSON。", user, temp=0.1, max_tokens=12000)
    got = {int(x["k"]): x["m"] for x in lj(s)["labels"]}; return [got.get(k, "?") for k in range(len(ss))], u
def dist(c): t = sum(c.values()) or 1; return {k: v / t for k, v in c.items()}
def js(p, q, keys):
    def kl(a, b): return sum(a.get(k, 0) * math.log((a.get(k, 0) + 1e-9) / (b.get(k, 0) + 1e-9)) for k in keys if a.get(k, 0) > 0)
    m = {k: (p.get(k, 0) + q.get(k, 0)) / 2 for k in keys}; return round((kl(p, m) + kl(q, m)) / 2, 3)
def move_report(moves):
    val, gaps = move_gaps(moves); mv = [m for m in moves if m in MOVES]
    return {"uni": val, "js_uni": None, "js_bi": None, "first": mv[0] if mv else "?", "last": mv[-1] if mv else "?", "gaps": gaps, "n": len(mv)}
def struct_misses(f):
    m = []
    if f["numbers"] > 8: m.append("全文数字 %d 个（含汉字数字）要 ≤8" % f["numbers"])
    if not (1200 <= f["chars"] <= 3200): m.append("篇幅 %d 字 要 1200 到 3200" % f["chars"])
    if f["para_lead"] or f["heading_like"]: m.append("有编号段首或小标题样短行 要 0")
    if f["closer"]: m.append("有收尾套话 要 0")
    if not (26 <= f["sent_mean"] <= 50): m.append("句子均长 %.1f 要 26 到 50" % f["sent_mean"])
    if f["sent_cv"] < 0.5: m.append("句长变化系数 %.2f 要 ≥0.5" % f["sent_cv"])
    if f["comma_only_paras"]: m.append("有整段只用逗号的段 要 0")
    return m

def lenient_json(s):
    s = s.strip(); s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.S)
    try: return json.loads(s)
    except Exception: pass
    i, j = s.find("{"), s.rfind("}")
    return json.loads(s[i:j + 1])

STAGE1 = ("你是作者本人的研究助理。读下面这篇流水线写出的文章，只输出一个 JSON，不输出别的：\n"
          '{"facts":[{"n":1,"fact":"一句话事实，带原文里的数字和来源名","numbers":["原文里这条事实用到的数字，原样"]}],'
          '"quotes":["原文里直接引用过的别人原话，没有就空"],'
          '"angles":[{"claim":"一句极端的、有争议的、读者会想反驳的判断，材料能撑住","why":"为什么有争议","facts":[编号]}],'
          '"pick":选中的 angle 下标,"keep_numbers":["撑住这个判断的数字，最多五个，原样"],'
          '"case":{"who":"材料里的一个具体的人或账号","what":"他做了什么","result":"结果"},'
          '"drop":"一句话说明扔掉了哪一类材料"}\n'
          "要求：angles 给三个，按争议程度排序，最极端但材料撑得住的排第一；不要正确的、平衡的、谁都同意的判断。keep_numbers 最多五个。只输出 JSON。\n\n=====\n")


N = int(sys.argv[2]) if len(sys.argv) > 2 else 2
arts = {a["id"]: a for a in json.load(io.open(sys.argv[1], encoding="utf-8"))}   # [{"id","title","text"}]
ids = list(arts)
system = PERSONA + "\n\n" + INSTR
USER = ("下面是事实清单（JSON）。按系统指令和人格从零写一篇文章：只讲 pick 选中的那个判断；数字只能用 keep_numbers 里的，最多五个，阿拉伯数字和汉字数字都算；case 讲成一段叙述；quotes 里有原话就引一句；其余事实能扔就扔。"
        "动作配比照人格里的 next_move 表：判断只占五分之一，铺垫、例子、解释原因、转折、提问、自嘲撑起其余，一两句狠话就够。一千二百到三千字。只输出正文。\n\n")
for aid in ids:
    out_p = "deai-write-%s.json" % re.sub(r"[^A-Za-z0-9_-]", "_", str(aid))[:24]
    if os.path.exists(out_p): print(aid[:8], "exists, skip", flush=True); continue
    a = arts[aid]; t0 = time.time(); log = {"id": aid, "title": a.get("title"), "model": MODEL, "persona": os.environ.get("DEAI_PERSONA", "personas/CROSSOVER.ilang.md"), "drafts": []}
    try:
        s1, u1, _ = chat("只输出 JSON。", STAGE1 + a["text"], temp=0.3); sheet = lenient_json(s1); log["sheet"] = sheet; log["stage1_usage"] = u1
        print(aid[:8], "sheet ok | angle:", (sheet.get("angles") or [{}])[sheet.get("pick", 0) if isinstance(sheet.get("pick"), int) else 0].get("claim", "")[:60], flush=True)
    except Exception as e:
        log["stage1_error"] = str(e)[:200]; json.dump(log, io.open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(aid[:8], "stage1 failed", str(e)[:80], flush=True); continue
    user = USER + json.dumps(sheet, ensure_ascii=False, indent=1)
    for i in range(N):
        try: txt, u, fin = chat(system, user)
        except Exception as e: print(aid[:8], "draft", i + 1, "ERR", str(e)[:80], flush=True); continue
        f = features(txt); sm = struct_misses(f)
        try: moves, ul = label(txt); mr = move_report(moves)
        except Exception as e: moves, mr = [], {"gaps": ["标注失败"], "first": "?", "last": "?", "uni": {}, "js_uni": 9, "js_bi": 9, "n": 0}
        log["drafts"].append({"draft": i + 1, "text": txt, "features": f, "struct_misses": sm, "moves": moves, "move_report": mr, "usage": u, "finish": fin})
        print(aid[:8], "draft", i + 1, "chars", f["chars"], "numbers", f["numbers"], "| struct", len(sm), "gaps", len(mr["gaps"]), "| cost", u.get("cost"), flush=True)
    if log["drafts"]: log["pick"] = min(range(len(log["drafts"])), key=lambda k: (len(log["drafts"][k]["struct_misses"]) + len(log["drafts"][k]["move_report"]["gaps"]), k)) + 1
    log["secs"] = round(time.time() - t0); json.dump(log, io.open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE", flush=True)
