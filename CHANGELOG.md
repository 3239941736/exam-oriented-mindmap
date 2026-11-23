# Changelog · 应试导向的思维导图构建

本项目遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/) 与
[Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 约定。

## [1.0.0] - 2026-11-23

### Added

- 四层知识标准：严谨定义 / 公式符号表 / 通俗理解三件套 / 例题
- 「共享参数」组织法：用跨章节复用的参数串联知识点，配三步复画法
- 例题按真题分值构成与考频分档扩充：主力章 3+3，次主力与低频章 2+2
- 每章 1 道应用场景题，含标准答案 / 专业解析 / 通俗化理解
- `render.py`：知识点总纲、考频知识点、骨架图、背诵手册、填空记忆卡
- `mindmap.py`：知识体系图（共享参数 + 章节骨架 + 四层内容 + 例题 + 真题占比标注）
- `verify.py`：110+ 项自检关卡，要求两次运行输出逐字节一致

### Notes

- 不附带具体学科内容，仅提供规范与脚本
- 依赖：Python 3.10+、`latex2mathml`（公式转 MathML，离线可用）

