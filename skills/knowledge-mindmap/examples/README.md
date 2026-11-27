# 参考实现（汽车理论那一套）

这套脚本是 `knowledge-mindmap` 的活样板，改三处即可用于新科目：

1. `render.py` 顶部 `BASE`（自动按脚本位置推断，通常不用改）
2. `kb/` 目录：放 `ch1..chN.json`、`detail.json`、`intuition.json`、`examples.json`
3. 输出目录 `输出/`

运行：

```bash
python render.py     # 01/02/03/04/05
python mindmap.py    # 08 知识体系（主交付：共享参数 + 骨架 + 四层 + 例题）
python zhenti.py     # 06 真题分类（需要真题文本；没有可跳过）
python match.py      # 07 知识点↔真题（同上）
python verify.py     # 自检：两次运行逐字节一致 + 全部断言通过
```

样例数据是 `kb_demo/`（1 章 3 知识点，中性示例），可直接对照字段写法。

## 例题分层

- `examples.sample.json`：基础 2 分析 + 2 计算 / 章
- `extra.sample.json`：按考频给主力章加题（第 1、4、5、6 章各 +1 分析 +1 计算）
- `scenarios.sample.json`：每章 1 道应用场景题（标准答案 / 专业解析 / 通俗化理解）
- 渲染时三者合并；自检会校验「题量是否与考频匹配」'

## 脚本清单（v1.1.0）

| 脚本 | 作用 | 关键参数 |
|---|---|---|
| `render.py` | 生成总纲 / 考频页 / 骨架图 / 背诵卡 / 填空卡 | `KB`、`OUT` |
| `mindmap.py` | 生成主交付 `08_知识体系导图.html`（四层 + 插图 + 公式） | `KB`、`OUT` |
| `study.py` | 生成复习计划与闭卷自测 | `KB`、`OUT` |
| `verify.py` | 内容关卡（126 项示例断言） | — |
| `questions.py` | 知识点基础题库（四题型） | `--kb` `--out` `--title` `--copy-to` |
| `mindmap_pdf.py` | HTML → 打印版 → PDF → 多副本 | `--html` `--pdf` `--copy-to` `--edge` |
| `knowledge_gate.py` | 总关卡 + 自证 | `--project` `--kb` `--deliver` `--review` `--selftest` |
| `sync_outputs.py` | 多副本哈希同步 | `--src` `--dest` `--skip` |
| `figures_mpl.py` | 按 JSON 规格生成 SVG 曲线 | `--spec` `--out` |
| `img_cache.py` | 图片检查缓存 | `--need` `--record` `--stat` `--cache` |
| `decode_data.py` | 为每道题生成数据解读（参数表 + 专业写法解码） | `--kb` |

`kb_demo/` 是中性示例（1 章 3 知识点），用于跑通流程；`figures.demo.json` 是曲线图规格示例。
