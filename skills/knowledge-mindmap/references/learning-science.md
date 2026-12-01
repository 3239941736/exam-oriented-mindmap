# 学习科学原则（学习辅助类 skill 的共同底座）

> 版本：2026-11-28 v1.0
> 适用：`knowledge-mindmap`、`exampass`、`the-learning-skill`、`homework-answer-verify`，
> 以及一切「给人学」的产物（讲义、复习资料、题库、自测、导图）。
> 用法：生成或修改学习资料前读一遍；交付前按第五节核对表逐条过。
> 原则：**只写有实验证据、且能在产物里落地成字段或断言的做法**；做不到的宁可不写。

---

## 一、为什么需要这份底座

「把资料整理得很全」和「让人真的学会」是两件事。前者靠信息组织，后者靠**认知加工**。
本机复习资料多次出现同一退化：内容越写越厚、读者越来越被动、考前仍然不会独立做题。
本文件把证据最强、又最容易在文档/HTML 产物里实现的做法固化下来。

判定标准一句话：**读者合上资料，能不能自己把结构画出来、把题做对。**

---

## 二、十条原则

### 1. 检索练习优先于重复阅读（testing effect）

- **证据**：Roediger & Karpicke, *Psychological Science* 2006, 17(3):249–255；
  Karpicke & Roediger, *Science* 2008, 319:966–968。反复提取（自测）在延迟测验上显著优于反复阅读。
- **反例**：先通读三遍再自测——顺序错了，通读制造的熟悉感会抑制提取努力。
- **落地**：每点配闭卷可答的提取题，答案默认折叠；题目放在前面或紧随小节；提问角度必须改变
  （术语→定义、公式→单位、现象→机理），不得照抄正文原句。

### 2. 分散练习，间隔按表现自适应

- **证据**：Cepeda et al., *Psychological Bulletin* 2006, 132(3):354–380；
  Dunlosky et al., *PSPI* 2013, 14(1):4–58（十种学习法里只有「练习测试」「分散练习」评为高效用）。
- **反例**：写死 1/2/3/5/7/10/14/20/30 天却不看正确率——强项反复占时间，弱项间隔过长。
- **落地（FSRS 简化版）**：

  | 本轮正确率 | 下次间隔 |
  |---|---|
  | ≥ 85% | 当前间隔 × 1.8（上限 60 天） |
  | 60%–85% | 维持 |
  | < 60% | 回退一档（至少回到 1 天）+ 进错题本 |

  计划表必须有「正确率 / 下次间隔 / 依据」三列；首次间隔 ≤ 1 天，当天学完当天测。

### 3. 交错练习（interleaving）

- **证据**：Rohrer & Taylor 2007；Rohrer, Dedrick & Stershic, *JEP: Applied* 2015。
- **落地**：自测卷下半部跨章混排，混排 ≥ 总题量 30%；同「共享参数/共享方法」的题相邻，
  形成对比而非随机打乱；卷首写明覆盖章节；计划表标注「交错卷日」。

### 4. 工作样例效应 + 渐隐（worked example → faded → independent）

- **证据**：Sweller & Cooper, *Cognition and Instruction* 1985, 2(1):59–89；
  Renkl & Atkinson 2003。新手看完整样例效率高于直接做题，但样例不能一直给。
- **落地**：每类计算题三级台阶，缺一不可：

  | 级别 | 形式 | 学习者要做 |
  |---|---|---|
  | L1 完整样例 | 步骤全给 + 每步一句「为什么」 | 读懂并能复述 |
  | L2 渐隐题 | 前 2 步给，后 2 步留空 + 提示 | 补全 |
  | L3 独立题 | 只给题面 | 独立完成 |

  只有 L1 = 只做了「看得懂」的错觉。

### 5. 自我解释（self-explanation）

- **证据**：Chi et al., *Cognitive Science* 1994, 18(3):439–477。
- **落地**：每个例题后固定「**自问**：为什么这一步成立？（不看答案，用自己的话说）」；
  每个公式后「**自问**：它在什么条件下失效？」；答案区给「参考解释」而非唯一标准答案。

### 6. 生成效应（generation effect）

- **证据**：Slamecka & Graf, *JEP: Human Learning and Memory* 1978, 4(6):592–604。
- **落地**：定义前留「先写你自己的理解」框再给严谨定义；填空挖**术语本身**而不是修饰词；
  允许先答错再看答案。

### 7. 元认知校准

- **证据**：Koriat & Bjork 2005（熟悉感造成胜任错觉）；Dunlosky & Rawson 2012（过度自信→低成绩）。
- **落地**：自测答前给 1–5 信心分，答后统计「信心−实际」偏差；>1 分的知识点标「**高危盲区**」，
  下一轮优先复习；资料首页明确提醒「读完觉得懂 ≠ 能默写」。

### 8. 合意困难（desirable difficulties）

- **证据**：Bjork & Bjork 2011。适度困难（间隔、交错、少提示）提升长期保持，尽管当下感觉更差。
- **落地**：答案/提示默认折叠；题干不给方法提示（不写「用××定理求」）；单位与条件藏进题面。
  但**不要**制造无关困难（生僻表述、排版混乱），那是噪音。

### 9. 双编码与多媒体一致性

- **证据**：Paivio 双编码理论；Mayer 多媒体学习原则（一致性、信号、分段）。
- **落地**：能画清的机理必须配图，图注「图题 ｜ 出处」；图文同屏相邻；装饰性插图不加。

### 10. 认知负荷控制

- **证据**：Sweller 认知负荷理论；分段原则。
- **落地**：单节新概念 ≤ 7 个，超出拆节；长表给「一句话结论」；同一定义不在多处换措辞重复。

---

## 三、原则 → 产物字段/断言映射

| 原则 | 产物 | 可自动断言的判据 |
|---|---|---|
| 1 检索练习 | 闭卷自测、题库 | 答案在 `<details>` 内；题量 ≥ 知识点数 |
| 2 自适应间隔 | 复习计划 | 每行含「正确率 / 下次间隔 / 依据」 |
| 3 交错 | 自测下半部 | 混排 ≥30%；卷首写明覆盖章节 |
| 4 样例渐隐 | 例题区 | 每类计算题 L1/L2/L3 各 ≥1 |
| 5 自我解释 | 例题、公式块 | 「自问」数 ≥ 例题数 + 公式数 |
| 6 生成效应 | 定义块、填空 | 定义前有输入框；填空答案 = 术语 |
| 7 校准 | 自测页 | 每题有 1–5 信心选择；末尾有偏差统计 |
| 8 合意困难 | 自测页 | 答案/提示默认折叠 |
| 9 双编码 | 导图、插图 | 图注齐全且图文相邻 |
| 10 认知负荷 | 章节结构 | 单节新概念 ≤ 7 |

> 能跑断言就跑（`verify.py` / `knowledge_gate.py` 增补）；跑不了的写进交付说明的「人工核对」项。
> **不得**声称「已按学习科学优化」却没有可验证痕迹。

---

## 四、反面案例（本机真实踩过）

1. **先通读后自测**：60 页资料，自测在最后 → 读完已耗尽，自测变翻答案。改为每章小结即测。
2. **固定 30 天计划**：不看正确率 → 强项重复 20 次、弱项只碰 2 次。改为自适应间隔。
3. **只有完整样例**：解析漂亮但读者没独立写过一步 → 补 L2 渐隐题。
4. **题面带方法提示**：写「用动能定理求…」→ 读者不需要判断方法，考场判断不出来。去掉提示。
5. **答案不折叠**：答案就在题下，视线扫过去等于没测 → 默认折叠，打印时展开。

---

## 五、交付前核对表

- [ ] 每个知识点都有闭卷提取题，答案折叠
- [ ] 自测卷含跨章混排，比例 ≥30%，卷首写明覆盖范围
- [ ] 复习计划自适应（正确率 → 间隔），不是固定天数
- [ ] 每类计算题有 L1/L2/L3 三级台阶
- [ ] 例题与公式后有「自问」行
- [ ] 定义前有「先写你的理解」框，填空挖的是术语
- [ ] 自测有 1–5 信心分与偏差统计
- [ ] 提示与答案默认隐藏
- [ ] 有图的知识点图注齐全、图文相邻
- [ ] 单节新概念 ≤ 7 个

---

## 六、引用清单

1. Roediger & Karpicke (2006). Test-enhanced learning. *Psychological Science*, 17(3), 249–255.
2. Karpicke & Roediger (2008). The critical importance of retrieval for learning. *Science*, 319, 966–968.
3. Cepeda et al. (2006). Distributed practice in verbal recall tasks. *Psychological Bulletin*, 132(3), 354–380.
4. Dunlosky et al. (2013). Improving students' learning with effective learning techniques. *PSPI*, 14(1), 4–58.
5. Rohrer & Taylor (2007). The shuffling of mathematics problems improves learning. *Instructional Science*, 35, 481–498.
6. Sweller & Cooper (1985). The use of worked examples as a substitute for problem solving. *Cognition and Instruction*, 2(1), 59–89.
7. Renkl & Atkinson (2003). Structuring the transition from example study to problem solving. *Educational Psychologist*, 38(1), 15–22.
8. Chi et al. (1994). Eliciting self-explanations improves understanding. *Cognitive Science*, 18(3), 439–477.
9. Slamecka & Graf (1978). The generation effect. *JEP: Human Learning and Memory*, 4(6), 592–604.
10. Bjork & Bjork (2011). Making things hard on yourself, but in a good way.
11. Koriat & Bjork (2005). Illusions of competence in monitoring one's knowledge. *JEP: LMC*, 31(2), 187–194.
12. Dunlosky & Rawson (2012). Overconfidence produces underachievement. *Learning and Instruction*, 22(4), 271–280.
13. Anderson & Krathwohl (2001). *A Taxonomy for Learning, Teaching, and Assessing*（Bloom 二维修订版）.
14. Paivio (1986). *Mental Representations*；Mayer (2009). *Multimedia Learning*.
