# -*- coding: utf-8 -*-
"""Label every sentence of a text set with a discourse move (model perceives), so code can build the next-move table.
usage: label_moves.py <in.json: [{"id":..,"text":..}]> <out.json>
env: DEAI_API_BASE (OpenAI-compatible /v1), DEAI_API_KEY, DEAI_MODEL"""
import io, json, os, sys, re, urllib.request, time
items = json.load(io.open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]
BASE = os.environ.get("DEAI_API_BASE", os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/"); KEY = os.environ.get("DEAI_API_KEY") or os.environ.get("OPENAI_API_KEY") or ""; MODEL = os.environ.get("DEAI_MODEL", "z-ai/glm-5.3")
MOVES = ["判断", "举例", "解释原因", "让步", "转折", "反问", "提问", "自嘲认错", "攻击讽刺", "跑题插话", "拉回主线", "铺垫背景", "呼应读者", "感叹情绪"]
def sents(t): return [s.strip() for s in re.split(r"(?<=[。！？!?；])", t.replace("\n", "")) if len(s.strip()) > 1]
def chat(system, user, temp=0.1, max_tokens=12000):
    payload = {"model": MODEL, "temperature": temp, "max_tokens": max_tokens, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=900) as r: d = json.loads(r.read().decode())
    return (d["choices"][0]["message"].get("content") or "").strip(), d.get("usage", {})
def lj(s):
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s.strip(), flags=re.S)
    try: return json.loads(s)
    except Exception: i, j = s.find("{"), s.rfind("}"); return json.loads(s[i:j + 1])
SYS = "你是话语分析标注员。每句话只给一个动作标签，标签只能从给定集合里选。只输出 JSON。"
res = json.load(io.open(out, encoding="utf-8")) if os.path.exists(out) else {}
batch, B = [], []
def flush():
    if not batch: return
    lines = []
    for it in batch:
        for k, s in enumerate(it["sents"]): lines.append("%s|%d|%s" % (it["id"], k, s))
    user = ("标签集合：" + "、".join(MOVES) + "\n每行格式 文本编号|句号|句子。对每一行输出一个标签。输出 JSON：{\"labels\":[{\"id\":\"文本编号\",\"k\":句号,\"m\":\"标签\"}]}，行数和输入一致。\n\n" + "\n".join(lines))
    for attempt in range(2):
        try:
            s, u = chat(SYS, user); j = lj(s); got = {(x["id"], int(x["k"])): x["m"] for x in j["labels"]}
            for it in batch: res[it["id"]] = {"sents": it["sents"], "moves": [got.get((it["id"], k), "?") for k in range(len(it["sents"]))], "usage": u.get("cost")}
            print("batch", len(res), "texts | cost", u.get("cost"), "| unlabeled", sum(m.count("?") for m in (res[it["id"]]["moves"] for it in batch)), flush=True); break
        except Exception as e:
            print("batch ERR", str(e)[:120], flush=True); time.sleep(5)
    json.dump(res, io.open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
n = 0
for it in items:
    if it["id"] in res: continue
    ss = sents(it["text"])
    if not ss: continue
    batch.append({"id": it["id"], "sents": ss}); n += len(ss)
    if n >= 90: flush(); batch, n = [], 0
flush(); print("DONE", len(res), flush=True)
