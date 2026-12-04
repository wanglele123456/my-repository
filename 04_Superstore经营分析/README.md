# 04 · Superstore 经营分析（简历主项目）

**难度**：中等偏上（端到端）  
**建议时长**：2-3 周  
**目标**：从脏数据一路做到可交互看板，这是你简历上最主要的一个项目。

## 数据

`data/superstore.csv`，共 10296 行，由两部分拼成：

- 前 9994 行：正常销售明细
- 末尾 302 行：1 行 `Returned,Order ID` 表头 + 301 条退货订单号

**注意 1**：日期混用了 `MM-DD-YYYY` 和 `MM/DD/YYYY` 两种写法，直接 `pd.to_datetime` 可能解析错。推荐 `format="mixed"`，不要加 `dayfirst=True`（会产生 1700 多条发货早于下单的脏数据）。

**注意 2**：`Returned` 那一段不是销售记录，读入后要单独切出来，再按 Order ID 给销售表打退货标记。

关键字段：

| 字段 | 说明 |
|------|------|
| Order ID / Order Date / Ship Date | 订单号、下单日期、发货日期 |
| Ship Mode | 配送方式 |
| Customer ID / Segment | 客户、客户类型（Consumer/Corporate/Home Office） |
| Region / State / City | 地区 |
| Category / Sub-Category / Product Name | 品类 / 子品类 / 商品 |
| Sales / Quantity / Discount / Profit | 销售额、数量、折扣、利润 |

## 任务清单

### 第 1 步：清洗
- [ ] 切出末尾 301 条退货订单号，按 Order ID 给销售表打 `Returned` 标记
- [ ] 日期转成 datetime，并检查 `Ship Date - Order Date` 是否为负
- [ ] `Postal Code` 转字符串（有前导 0）
- [ ] 检查重复订单行、负利润、折扣 > 1 的异常
- [ ] 新增 `ShippingDays = Ship Date - Order Date`
- [ ] 新增 `Year`、`Month`、`YearMonth`

### 第 2 步：经营分析
- [ ] 销售额、利润、利润率按月趋势
- [ ] 各品类 / 子品类的销售额与利润率
- [ ] 折扣区间 vs 利润率（分箱：0, 0-10%, 10-20%, 20-30%, 30%+）
- [ ] 哪些子品类在亏钱？亏多少？
- [ ] 各地区 / 各州的销售与利润对比
- [ ] 客户类型（Segment）贡献对比
- [ ] 配送时长与配送方式的关系
- [ ] 找出"高销售低利润"的订单特征

### 第 3 步：结论
- [ ] 写出 3-5 条业务结论，每条必须有数字支撑
- [ ] 给出 2 条可执行建议（例如：折扣超过 X% 的订单需要审批）

### 第 4 步：看板
- [ ] 用 Streamlit 做 1 个页面：
  - 顶部 4 个指标卡：总销售额、总利润、利润率、订单数
  - 月度趋势折线图
  - 品类利润率条形图
  - 地区筛选器
  - 折扣-利润散点图
- [ ] 本地运行：`streamlit run app/streamlit_app.py`

### 第 5 步：包装
- [ ] README 写清：背景、数据、方法、结论、截图
- [ ] 把 3 张核心图放进 README
- [ ] （加分）部署到 Streamlit Community Cloud，简历里放链接

## 交付物

```
04_Superstore经营分析/
├── data/superstore.csv
├── notebooks/01_数据清洗.ipynb
├── notebooks/02_经营分析.ipynb
├── app/streamlit_app.py
├── images/                ← 看板和分析图截图
└── README.md
```

## 验收标准

- 清洗后的数据能一键重跑生成
- 每个结论都能追溯到具体数字
- 看板能按地区/品类筛选，不是静态图片
- README 打开 30 秒内能看懂你做了什么

## 简历可以这样写

> 独立完成 Superstore 10296 条零售订单的端到端分析：清洗日期与异常折扣，构建发货时长特征，发现折扣超过 30% 的订单利润率为 -X%，并提出折扣审批阈值建议；使用 Streamlit 搭建可交互经营看板，支持按地区和品类下钻。

> 使用 pandas + matplotlib 完成销售与利润分析，识别出 X 个亏损子品类（合计亏损 $X），输出月度趋势与区域对比报告，看板部署于 Streamlit Cloud。

> 把上面两条里的 X 换成你算出来的真实数字。没有数字的简历项目等于没写。

## 常见坑

- 利润率 = `Profit / Sales`，不是 `Profit / Quantity`。
- 折扣是 0-1 的小数，不是百分数。
- 负利润不一定异常，可能是清仓；先看分布再决定要不要删。
- 不要为了好看把亏损订单删掉，那正是分析价值所在。
