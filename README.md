# 数据分析作品集 · 从入门到简历级

这套目录不是"下载来跑一遍"的教程，而是按 **简单 → 难** 排好的 4 个练习项目。每个项目都有明确任务、验收标准和简历写法，代码要你自己写。

## 怎么打开

双击 `数据分析作品集.code-workspace`，VS Code 会同时打开：

- 本目录（02 / 03 / 04 三个项目）
- `01_pandas基础练习`（已有的 pandas_exercises 仓库）

## 第一次打开要做的 3 件事

1. Jupyter 和 SQLite 扩展已经装好；如果右下角还弹"安装推荐扩展"，直接点安装。
2. `Ctrl + Shift + P` → `Python: Select Interpreter` → 选 `.venv\Scripts\python.exe`。
3. 打开任意 `.ipynb`，右上角内核选 `Python 3 (数据分析作品集)`，就能逐格运行。

## 路线图

| 阶段 | 项目 | 建议时长 | 练什么 | 最终产出 |
|------|------|----------|--------|----------|
| 01 | pandas 基础练习 | 2 周 | Series/DataFrame、筛选、分组、合并、时间序列 | 把 11 个主题过一遍 |
| 02 | 泰坦尼克生存分析 | 1 周 | 缺失值、特征构造、分组对比、可视化 | 一份 6-8 页的 EDA 报告 |
| 03 | Chinook 音乐商店 SQL | 1-2 周 | 多表 JOIN、聚合、子查询、窗口函数 | 10 个业务问题的 SQL 答案 |
| 04 | Superstore 经营分析 | 3 周 | 端到端清洗、利润分析、看板 | Notebook 报告 + Streamlit 看板 |

## 环境

已经建好 `.venv`（Python 3.13 + pandas 2.2.3）。

在 VS Code 里选解释器：

1. `Ctrl + Shift + P`
2. 输入 `Python: Select Interpreter`
3. 选 `D:\AI生成\数据分析作品集\.venv\Scripts\python.exe`

01 的 pandas_exercises 用的是另一个 Python 3.7 环境，它的目录里有单独的 VS Code 设置，不用手动切。

## 做项目的规矩

1. **先自己写**，卡住先查官方文档，再看参考答案。
2. 每个项目结束必须有：`README.md` + 3 条业务结论 + 3-5 张图。
3. 不要把别人的 notebook 原样提交。简历上写的是你能讲清楚的东西。
4. 每完成一个阶段，在根目录 `进度.md` 里打勾。

## 简历怎么写

不要写"学习了 pandas"。要写"用 pandas 处理了 10296 行零售数据，发现折扣高于 40% 的订单贡献了 XX% 的亏损"。

每个项目的 README 里都给了 2 条可直接改写的简历句式。
