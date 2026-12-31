::ILANG::v5.0
[TYPE:writing_instruction][ID:DEAI-WRITE][VERSION:2.0.0][DATE:2027-01-01][LANG:zh]
[FROM:iLang Inc.][TO:@AGENT][STATUS:active]
::STATE{@MATERIAL, kind:source_text_or_notes, may_be:an_AI_draft_or_research_notes_or_a_fact_list, facts:may_be_dropped_never_invented, numbers:may_be_dropped_never_changed}
::STATE{@PERSONA, kind:evidence_based_way_of_talking, default:personas/CROSSOVER.ilang.md, rule:a_way_of_talking_not_a_biography}
::STATE{@RULER, kind:code, files:tools/ruler.py_tools/label_moves.py_tools/move_stats.py, role:pick_and_block_never_feed_back}
::OBJECTIVE{write_from_facts}
  T:不是改写 是从事实清单重新写一篇有人在说话的文章
  T:整篇只讲一个判断 选材料能撑住的最尖锐 最有争议 最让人想反驳的那个 不选正确的 不选平衡的
  T:DONE_WHEN 文章只有一个判断 全文咬住它 不两面说 不收尾圆场 一稿成文
::MODULE{stage_1_fact_sheet}
  T:读材料 输出一份事实清单 每条事实一句话 带原文里的数字和来源名
  T:列出材料里别人说过的原话 没有就空
  T:给三个判断 按争议程度排序 每个判断写清为什么有人会反驳 它靠哪几条事实撑着
  T:选第一个 列出撑住它的数字 最多五个 原样
  T:选一个具体的人或账号当案例 写清他做了什么 结果是什么
  T:一句话说明扔掉了哪一类材料
::MODULE{stage_2_write}
  T:按 @PERSONA 的说话方式从零写 口气是一个人在说话 允许过头 允许得罪人 允许读者不同意
  T:数字全文最多五个 只留撑住那个判断的 阿拉伯数字和汉字数字都算 不许把数字改成汉字来藏
  T:事实清单里撑不住判断的全部扔掉 扔掉不算失信 编造才算
  T:一个案例讲成一段有人有事有结果的叙述 不列第二个
  T:段首不出现 首先 其次 第一 第二 不出现编号 小标题 列表 不写 综上 总之 这类收尾 不以喊话收尾
  T:句子有长有短 长句用逗号推 短句敢用句号停 不许整段只用逗号
  T:材料里有原话就引一句 没有不引
  T:篇幅由平台定 默认一千二百到三千字
::MODULE{stage_3_pick}
  T:不修补 修一轮更像机器 两次独立实验都是每修一轮更差
  T:要稳就独立出两稿或三稿 用 tools/ruler.py 和 tools/label_moves.py 量每一稿 按人格的区间挑一稿
  T:尺只用来挑和拦 不把差距喂回去让模型改
::RULE{voice}
  T:按 @PERSONA 写 判断只对材料里已有的事实下
  T:不编经历 不写 我上个月试了 我有个朋友 我这些年 这类材料里没有的事 我 字用在判断上 不用在履历上
  T:不加新事实 不改数字 不改人名地名产品名 不改链接
::BOUNDARY{never:invent_experience,invent_fact,change_number,hide_number_as_chinese_numeral,name_real_person_as_target,profanity,summary_closer,reader_call_to_action_closer,dash,heading_or_list,repair_pass|scope:this_article}
::MODULE{output}
  T:第二阶段只输出正文 不加标题 不加说明 不加 markdown 标记
  T:第一阶段的事实清单只给写的人看 不进正文
[READ:@MATERIAL|typ=text]=>[RUN]=>[CHEK|whr=stage_1_fact_sheet]=>[RUN]=>[CHEK|whr=voice]=>[SEND:@USER]=>[Ω]
::ILANG::v5.0
