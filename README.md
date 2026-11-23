# 应试导向的思维导图构建

面向考试的思维导图构建方法：把一门课整理成「能自己画出导图、能直接上考场」的学习资料。一套可复用、自带验收关卡的知识点整理规范。

## 它解决什么问题

多数复习资料只堆结论：给了公式不说符号是什么，说了知识点不说它跟别的知识点共用哪些参数，
更没有例题检验。结果是「看得懂每一句，但合上书搭不出框架」。

这个 skill 用四层结构把知识点做实：

1. **定义** —— 是什么、边界在哪，不是只堆结论
2. **公式符号表** —— 每个符号的中文含义、单位、典型值，参数是常量还是随工况变化
3. **通俗理解** —— 一句话白话 + 生活类比 + 教材案例翻译
4. **例题** —— 按真题分值/考频分配题量，每题标准答案 + 通俗解析；每章另配一道应用场景题

配套一条硬标准：**初学者只看这份资料，能不能自己画出结构正确的思维导图。**

## 核心方法：用「共性」组织，不用「关联强弱」

- 抽出跨章节反复出现的**共享参数**（如轮胎半径 r、整车质量 m、附着系数 φ），它们是知识网络的连接点
- 每个参数卡片列出用到它的全部知识点
- 给三步复画法：先摆参数 → 再挂公式（公式就是连接线）→ 最后补性质

## 快速开始

把 `skills/knowledge-mindmap/` 复制到你的 skills 目录（如 `~/.claude/skills/` 或 `$CODEX_HOME/skills/`），
或用 `skill-installer`：

```bash
python scripts/install-skill-from-github.py --repo <owner>/knowledge-mindmap --path skills/knowledge-mindmap
```

然后在会话里说「用 knowledge-mindmap 整理这门课」，按 `SKILL.md` 的四层标准填 `kb/*.json`，
依次运行：

```bash
python examples/render.py     # 01 总纲 / 02 考频 / 03 骨架图 / 04 背诵 / 05 填空
python examples/mindmap.py    # 08 知识体系（主交付：共享参数 + 骨架 + 四层 + 例题）
python examples/verify.py     # 自检：两次运行逐字节一致 + 全部断言通过
```

## 仓库结构

```
skills/knowledge-mindmap/
├── SKILL.md              规范与流程（skill 入口，带 name/description frontmatter）
└── examples/
    ├── render.py         五件套渲染
    ├── mindmap.py        知识体系图（共享参数 + 通俗层 + 例题）
    ├── verify.py         100+ 项自检关卡
    └── README.md         字段说明与复用方法
```

> 本仓库**不附带具体学科内容**，只给规范与脚本；数据格式见 `examples/README.md`。

## 验收标准（写进流程，不是口号）

`verify.py` 断言：定义齐全、公式必有符号表、通俗三层齐全、共享参数 ≥8、
例题题量与考频匹配、页面块数与数据条数一致、两次运行输出逐字节相同。
**不通过不交付。**

## 许可

MIT，见 [LICENSE](LICENSE)。

