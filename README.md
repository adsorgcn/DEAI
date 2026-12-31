# DeAI

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24028757.svg)](https://doi.org/10.5281/zenodo.24028757)
[![iLang in use](https://ilang.ai/api/pulse-badge)](https://ilang.ai/pulse/)

## 2.0：从事实重写，不改写 / 2.0: write from facts, do not edit

2.0 换了题。1.x 把一篇 AI 初稿改得像人，守住全部信息只换口气，机器人流水线上跑出来的文章朱雀照样判 AI：信息本身就是机器签名，一篇正确、全面、谁也不得罪的调研汇编，人不会这么写。2.0 的做法是三步：先从材料提一份事实清单，选材料能撑住的最尖锐、最有争议、最让人想反驳的一个判断；再按一份证据人格一稿成文，数字最多留五个，一个案例讲成叙述，其余扔掉；尺是代码，只在几稿里挑一稿，不把差距喂回去修。修一轮更像机器，两次独立实验都是每修一轮更差。

2027-01-01 的对照，同一篇流水线文章（朱雀原判 0 人工 / 1.00 AI，detect 82）：1.x 改写后 0.23 人工；2.0 用证据人格一稿成文，两稿分别 0.79 和 1.00 人工，detect 18。常量钉死：同一篇、同一事实清单、同一判断、同一模型同温度、同一把尺、同一个朱雀账号。朱雀只是参照，不是标准。

Version 2.0 changes the task. 1.x edited an AI draft toward a human voice while keeping every fact; on an unattended pipeline the result still read as machine text, because the information itself is the signature: a correct, complete, inoffensive survey is not how a person writes. 2.0 does three things: extract a fact sheet and pick the single most controversial judgment the facts can carry; write one draft in an evidence-based persona, keeping at most five numbers and one case told as a story; let a code ruler pick among drafts instead of feeding gaps back for repair. Repair passes made every draft more machine-like in two independent runs.

| 文件 | 是什么 |
|---|---|
| `WRITE.ilang.md` / `WRITE.iml.md` | 2.0 写法本体：事实清单、最争议的判断、按人格一稿成文、不修补；同名 .iml.md 是 IML 0.6 编译版（iml-protocol 0.6.2，反编译回来逐行相同） |
| `personas/CROSSOVER.ilang.md` / `.iml.md` | 证据人格 1.0.0：一位跨过很多行业、每次都被骂的中国互联网说话者的说话方式，12.8 万字公开访谈独白蒸出，不出现名字，不抄句子 |
| `personas/README.md` | 人格怎么蒸：语料、代码计数、分块提证据、动作标注、上句接下句表、边界 |
| `tools/` | 尺：`ruler.py` 结构项与动作占比区间、`label_moves.py` 句级动作标注、`move_stats.py` 与 `build_next_move.py` 转移表、`write.py` 参考实现 |

用法：把 `WRITE.ilang.md` 和 `personas/CROSSOVER.ilang.md` 一起给 AI，再给材料。要稳就让它独立出两稿，用 `tools/` 量，挑一稿。换人格照 `personas/README.md` 蒸一份自己的。

Use: give the AI `WRITE.ilang.md` together with `personas/CROSSOVER.ilang.md`, then the material. For a stable result ask for two independent drafts, measure them with `tools/`, keep one. To change the voice, distil your own persona as described in `personas/README.md`.

## 1.x：改写与个人画像（仍可用）/ 1.x editing modes (still available)

默认 MARK 模式把 AI 初稿改成带你自己声音的文字。保底层删套话、把全文收敛到定点（每个单元过五个测试，过不了就删，删掉的逐条列给你要回）、调节奏、标出该由你亲自写的位置，只标，不替你写。基调层先算这篇大概率谁读，再把整篇的基调、案例和引文定到那个读者身上：读者在市井，就用最直白的话和人人见过的场面；读者在高知，就引诗词典故。指纹是方言，不是脏字。

The default MARK mode has a floor and a tone layer. The floor removes filler, converges the draft (every unit passes five tests or is removed and listed for you to put back), restores rhythm and marks where your own voice belongs; it marks only, never writes for you. The tone layer estimates who will most likely read the piece and sets the register, the case domain and the quotation level to that reader. Dialect is the fingerprint, never profanity.

## 默认用法 / Default use

1. 打开 `prompt.md`，整篇复制到任何 AI。
2. 粘贴你的初稿，前面加 `DeAI:`。
3. 看输出第一行的读者估计，不对就一句话改。
4. 看 `[💬]` `[🗣]` `[📝]` 标记，自己填；`[🎯]` 案例留或换；`[🎯 缺画面]` 处写你自己的画面。
5. 正文后的收敛清单列了删掉的每一条，要回哪条一句话。

Open `prompt.md`, paste it into any AI, then send your draft prefixed with `DeAI:`. Check the reader estimate on the first line and correct it in one sentence if needed. Fill the `[💬]` `[🗣]` `[📝]` markers yourself; keep or swap each `[🎯]` case; write your own scene at each `[🎯 缺画面]`. The ledger after the text lists everything removed; put any of it back in one sentence.

## 个人写作 / Personal PROFILE mode

PROFILE 扩展支持显式请求：依据有来源的作者画像改写文字，或按你提供的事实与观点写草稿。画像可以保留讽刺、攻击性和方言，并说明何时使用；指纹是方言不是脏字，它不生成粗口，原稿里已有的粗口留还是去由你当次决定；它不通过固定的方言数量、问句数量或段落模板制造相似感。PROFILE 也先出读者估计，读者估计优先于画像里的体裁默认。

加载 `references/profile-mode-v1.2-2026-11-06.ilang.md`，同时提供你选定的作者画像和当前素材。通过技能使用时，`SKILL.md` 会先选择模式。没有显式 PROFILE 请求，继续使用原 MARK。直接粘贴默认 `prompt.md` 不会自动增加 PROFILE 能力。

已附 SUN 中文画像 1.1：`profiles/sun-v1.1-2026-10-03.ilang.md`。最方便的用法是完整复制 `sun-writing-v1.2-2026-11-06.ilang.md` 给 AI，再提供本次素材与写作要求；该文件已经内嵌执行规则 1.2 和画像 1.1。画像文件是证据记录，1.2 起里面的粗口模块只作证据，输出规则以执行规则为准。通过技能使用时可明确选定 PROFILE 与 SUN。也可以提供其他作者画像。

SUN 画像 1.1 用本人 2009 至 2020 年在赚客论坛的全部公开发言校准（去掉转载后约 48 万字原创文字），并保留本人历史消息与本人修订稿的证据。它不证明跨作者唯一性。画像缺失时会如实说明；历史对话里的经历、数字和具体事实不会自动搬进新稿。

PROFILE is an extension for explicit requests to rewrite or draft with a supplied, evidence-based author profile; the bundled SUN profile 1.1 is calibrated on the owner's public forum posts from 2009 to 2020. Load its separate iLang prompt and the selected profile. It preserves supported personal expression, dialect included, without fixed dialect or question quotas, and it never generates profanity. It prints a reader estimate first, and that estimate outranks the profile's genre defaults. Without an explicit PROFILE request, the original MARK workflow remains the default.

原始对话和论坛语料分析保存在本地私有分析目录；此仓库的集成材料只需包含派生画像。静态文件检查不能证明写作效果已经得到本人认可，合格以本人认可为准。

## 文件 / Files

| 文件 | 是什么 |
|---|---|
| `prompt.md` | MARK 默认产品本体，iLang v5.0 写的 |
| `*.iml.md` | 同名 iLang 文件的 IML 0.6 机器层编译版，用参考编解码器（iml-protocol 0.6.2）编译，给程序读 |
| `SKILL.md` | 模式路由与默认技能说明（中英日韩） |
| `references/profile-mode-v1.2-2026-11-06.ilang.md` | PROFILE 独立执行规则 1.2；需要指定作者画像 |
| `profiles/sun-v1.1-2026-10-03.ilang.md` | SUN 中文画像 1.1；证据编号、体裁分档与适用边界随文件提供；证据记录，不是输出规则 |
| `sun-writing-v1.2-2026-11-06.ilang.md` | SUN 一体化写作提示词，内嵌 PROFILE 执行规则 1.2 与画像 1.1，可直接复制使用 |

## 版本 / Version

2.0.1：补 WRITE.iml.md 与 personas/CROSSOVER.iml.md（IML 0.6 编译版，iml-protocol 0.6.2 参考编解码器，头部 #iml/0.6/ba5fde00dd69，反编译回来和 iLang 文件逐行相同）；正文一字未改。

2.0.0：WRITE 模式（WRITE.ilang.md）：事实清单 → 最争议的判断 → 证据人格一稿成文 → 代码尺在几稿里挑，不修补；证据人格 CROSSOVER 1.0.0 与蒸人格的方法（personas/）；尺与参考实现（tools/）。MARK 1.5.0 与 PROFILE 1.2 不变，仍是改一段已写好文字时的路径。

1.7.0：MARK 1.5.0，保底层加收敛算法：每个单元过五个测试（画面、唯一、增量、功能、不复述），过不了就删，一轮无删除为定点；删掉的逐条列在收敛清单，一句话可要回；缺画面处只标 [🎯 缺画面]，不替作者写。套话词表不动，PROFILE 1.2 不变。五个测试从番茄小说作家专区的文字自查课程收敛而来，取测试，不取小说域的实例。

1.6.2：只改文档：DOI 徽章改概念 DOI 直链，README 一处品牌写法，SKILL 的 MARK 版本钉对。

1.6.1：四个 .iml.md 用 IML 0.6 的参考编解码器（iml-protocol 0.6.2）重新编译，头部 #iml/0.6/ba5fde00dd69；iLang 正文一字未改。

1.6.0：MARK 1.4.0，数字分两档：公共数字能搜就搜并带出处与日期，搜不到不写；个人数字没有算法，原文怎么写就怎么留，不估算，不留空给用户填。去掉 [📊] 标记。PROFILE 1.2 不变。

1.5.1：加 CITATION.cff、.zenodo.json 与自动发版工作流，Zenodo 存档发 DOI；正文与 1.5.0 相同。

1.5.0：MARK 1.3.0（保底层不变，加读者估计、按置信加权的基调层、方言指纹、案例算法、引文逐字）加 PROFILE 1.2（读者估计优先于体裁默认、脏字不作指纹、方言只用有证据的词、引文逐字）。变更记录看 git tag。

## 引用 / Citation

概念 DOI（指向最新版本）：https://doi.org/10.5281/zenodo.24028757 。版本 DOI 见各 release，2.0.1 是 https://doi.org/10.5281/zenodo.25844140 ，2.0.0 是 https://doi.org/10.5281/zenodo.25842247 ，1.7.0 是 https://doi.org/10.5281/zenodo.25134851 ，1.6.2 是 https://doi.org/10.5281/zenodo.24812923 ，1.6.1 是 https://doi.org/10.5281/zenodo.24800261 ，1.6.0 是 https://doi.org/10.5281/zenodo.24030185 ，1.5.1 是 https://doi.org/10.5281/zenodo.24028758 。引用格式在 `CITATION.cff`，GitHub 页面右侧「Cite this repository」可直接复制。

Concept DOI (always resolves to the latest version): https://doi.org/10.5281/zenodo.24028757 . Each release has its own version DOI; 2.0.1 is https://doi.org/10.5281/zenodo.25844140 , 2.0.0 is https://doi.org/10.5281/zenodo.25842247 , 1.7.0 is https://doi.org/10.5281/zenodo.25134851 , 1.6.2 is https://doi.org/10.5281/zenodo.24812923 , 1.6.1 is https://doi.org/10.5281/zenodo.24800261 , 1.6.0 is https://doi.org/10.5281/zenodo.24030185 , 1.5.1 is https://doi.org/10.5281/zenodo.24028758 . The citation format is in `CITATION.cff`; use "Cite this repository" on the GitHub page.

```text
iLang Inc. (2027). DeAI: write from facts with one controversial judgment and an evidence-based persona (2.0.1). https://doi.org/10.5281/zenodo.24028757
```

## License

MIT. © 2026 iLang Inc.

基于 iLang 协议编写 · Written in iLang · [ilang.ai](https://ilang.ai)
