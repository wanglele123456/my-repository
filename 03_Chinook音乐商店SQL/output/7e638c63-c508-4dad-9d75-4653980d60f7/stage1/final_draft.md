# SQL 常用窗口函数详解：作用、用法与实例

## TL;DR

窗口函数（Window Function）是 SQL 里"**在不合并行的前提下，跨多行做计算**"的工具。普通 `GROUP BY` 会把多行压成一行，而窗口函数计算完之后**每一行都还在**，并把结果"贴回"到每一行上。它最擅长三件事：**排名**（ROW_NUMBER / RANK / DENSE_RANK）、**取前后行**（LAG / LEAD）、**累计与移动聚合**（SUM / AVG OVER）。本文所有例子都用真实的 Chinook 音乐商店数据库跑通，结果可直接对照。

---

## 一、先搞懂：窗口函数到底是什么

### 1.1 一句话理解

想象你在看一张 Excel 表。`GROUP BY` 相当于做了"数据透视"，把 412 笔订单压缩成 59 行客户汇总；而窗口函数相当于在表格右边**新增一列**，这一列的值由"当前行和它周围的一些行"共同算出来——但你原来的 412 行一行没少。

这就是为什么它叫"窗口"：每一行都能看到一个"行集合"（窗口），函数在这个窗口内计算。

### 1.2 统一语法骨架

```sql
函数名(列) OVER (
    PARTITION BY 分组列      -- 可选：把数据切成多个独立窗口（类似 GROUP BY，但不合并行）
    ORDER BY 排序列          -- 可选：决定窗口内行的先后顺序
    帧子句(Frame)            -- 可选：决定窗口"包含哪些行"，如 ROWS BETWEEN ... AND ...
)
```

三个部件的作用，用一句话各说清楚：

| 部件 | 作用 | 类比 |
|------|------|------|
| `PARTITION BY` | 把数据按列切成互不相干的组，函数在每组内部独立计算 | 相当于"分班计算"，各班互不干扰 |
| `ORDER BY` | 决定每组内谁先谁后，累计、排名、前后取值都依赖它 | 相当于"排队顺序" |
| 帧子句 | 精确规定"当前行的窗口从哪一行到哪一行" | 相当于"视野范围" |

### 1.3 本文所有例子的数据环境

- 数据库：Chinook 音乐商店示例库（SQLite）
- 主要用到两张表：
  - `Invoice`（订单表）：412 行，字段有 `InvoiceId`、`CustomerId`、`InvoiceDate`、`Total`
  - `Track`（曲目表）：3503 行，字段有 `TrackId`、`Name`、`UnitPrice`
- 为了输出简洁，例子里常加 `WHERE CustomerId = 1` 只看单个客户

> 说明：窗口函数在 MySQL 8.0+、PostgreSQL、SQL Server、Oracle、SQLite 3.25+ 都支持。本文用 SQLite 演示，语法与其他数据库基本一致。

---

## 二、排名类：ROW_NUMBER / RANK / DENSE_RANK

这三个函数都用来"打名次"，区别只在**遇到并列时怎么处理**。

### 2.1 ROW_NUMBER：不重复的连续行号

**作用**：给每一行分配一个从 1 开始的序号，**绝不重复**。即使两行数据完全相同，也会一个拿 1、一个拿 2。

**语法**：

```sql
ROW_NUMBER() OVER (PARTITION BY 分组列 ORDER BY 排序列)
```

**实例**：查看客户 1 的每一笔订单，按日期从新到旧编号。

```sql
SELECT CustomerId, InvoiceId, InvoiceDate, Total,
       ROW_NUMBER() OVER (PARTITION BY CustomerId ORDER BY InvoiceDate DESC) AS rn
FROM Invoice
WHERE CustomerId = 1
ORDER BY InvoiceDate DESC;
```

**输出**：

| CustomerId | InvoiceId | InvoiceDate | Total | rn |
|---|---|---|---|---|
| 1 | 382 | 2025-08-07 | 8.91 | 1 |
| 1 | 327 | 2024-12-07 | 13.86 | 2 |
| 1 | 316 | 2024-10-27 | 1.98 | 3 |
| 1 | 195 | 2023-05-06 | 0.99 | 4 |
| 1 | 143 | 2022-09-15 | 5.94 | 5 |

**最高频用法——每组取第一名**：

`ROW_NUMBER()` 最常见的实战价值，是配合 `WHERE rn = 1` 取"每组的最新一条/最贵一条"。比如取每个客户最近的一笔订单：

```sql
WITH t AS (
    SELECT CustomerId, InvoiceDate, Total,
           ROW_NUMBER() OVER (PARTITION BY CustomerId ORDER BY InvoiceDate DESC) AS rn
    FROM Invoice
)
SELECT CustomerId, InvoiceDate, Total
FROM t
WHERE rn = 1
ORDER BY CustomerId
LIMIT 5;
```

**输出**：

| CustomerId | InvoiceDate | Total |
|---|---|---|
| 1 | 2025-08-07 | 8.91 |
| 2 | 2024-07-13 | 0.99 |
| 3 | 2025-09-20 | 0.99 |
| 4 | 2025-10-03 | 1.98 |
| 5 | 2025-05-06 | 8.91 |

> 记住这个套路：先编号、再筛选。这是去重取 Top1 的标准解法，比 `GROUP BY + MAX` 再关联回原表更简洁。

### 2.2 RANK 与 DENSE_RANK：处理并列

**作用**：
- `RANK()`：并列时名次相同，**但会跳号**。两个人并列第 1，下一个就是第 3。
- `DENSE_RANK()`：并列时名次相同，**且不跳号**。两个人并列第 1，下一个还是第 2。

**实例**：按单价从高到低给曲目排名，同时看三种函数的差异。

```sql
SELECT TrackId, Name, UnitPrice,
       ROW_NUMBER() OVER (ORDER BY UnitPrice DESC) AS rownum,
       RANK()       OVER (ORDER BY UnitPrice DESC) AS rk,
       DENSE_RANK() OVER (ORDER BY UnitPrice DESC) AS drk
FROM Track
ORDER BY UnitPrice DESC, TrackId
LIMIT 6;
```

**输出**：

| TrackId | Name | UnitPrice | rownum | rk | drk |
|---|---|---|---|---|---|
| 2819 | Battlestar Galactica: The Story So Far | 1.99 | 1 | 1 | 1 |
| 2820 | Occupation / Precipice | 1.99 | 2 | 1 | 1 |
| 2821 | Exodus, Pt. 1 | 1.99 | 3 | 1 | 1 |
| 2822 | Exodus, Pt. 2 | 1.99 | 4 | 1 | 1 |
| 2823 | Collaborators | 1.99 | 5 | 1 | 1 |
| 2824 | Torn | 1.99 | 6 | 1 | 1 |

**怎么读这张表**：前 6 首歌单价都是 1.99（并列第一）。`rownum` 不管并列，硬排 1~6；`rk` 和 `drk` 都给 1。如果有第 7 首单价 0.99，那么 `RANK` 会给它 7（跳号），`DENSE_RANK` 会给它 2（不跳号）。

### 2.3 三者对比速查

| 函数 | 并列处理 | 名次是否连续 | 典型场景 |
|------|---------|------------|---------|
| `ROW_NUMBER()` | 不并列，强行排序号 | 连续 1,2,3... | 去重取 Top1、分页 |
| `RANK()` | 并列同名次，之后跳号 | 1,1,3,4... | 比赛排名（并列第 1 后是第 3 名） |
| `DENSE_RANK()` | 并列同名次，不跳号 | 1,1,2,3... | 分数档位、密集排名 |

---

## 三、偏移类：LAG / LEAD

### 3.1 LAG：取"前一行"的值

**作用**：返回当前行**之前**第 N 行的值。最常用来算"环比""与上一次的差值"。

**语法**：

```sql
LAG(列名, 偏移量, 默认值) OVER (PARTITION BY 分组列 ORDER BY 排序列)
```

- 偏移量默认为 1（前一行）
- 如果前面没有行了（第一行），默认返回 `NULL`，也可以传第三个参数指定默认值

**实例**：看客户 1 每笔订单与上一笔的金额差。

```sql
SELECT CustomerId, InvoiceDate, Total,
       LAG(Total) OVER (PARTITION BY CustomerId ORDER BY InvoiceDate) AS 上次金额,
       ROUND(Total - LAG(Total) OVER (PARTITION BY CustomerId ORDER BY InvoiceDate), 2) AS 差额
FROM Invoice
WHERE CustomerId = 1
ORDER BY InvoiceDate;
```

**输出**：

| InvoiceDate | Total | 上次金额 | 差额 |
|---|---|---|---|
| 2022-03-11 | 3.98 | NULL | NULL |
| 2022-06-13 | 3.96 | 3.98 | -0.02 |
| 2022-09-15 | 5.94 | 3.96 | 1.98 |
| 2023-05-06 | 0.99 | 5.94 | -4.95 |
| 2024-10-27 | 1.98 | 0.99 | 0.99 |
| 2024-12-07 | 13.86 | 1.98 | 11.88 |
| 2025-08-07 | 8.91 | 13.86 | -4.95 |

**怎么读**：第一行没有"上一次"，所以是 NULL；从第二行起，`上次金额` 就是上一笔的 `Total`，`差额` = 本次 - 上次。这就是环比增长的算法。

### 3.2 LEAD：取"后一行"的值

**作用**：和 `LAG` 相反，返回当前行**之后**第 N 行的值。常用来算"下一次""下一个状态"。

**语法**：

```sql
LEAD(列名, 偏移量, 默认值) OVER (PARTITION BY 分组列 ORDER BY 排序列)
```

**实例**：看每首曲目后面紧接着那首的价格。

```sql
SELECT TrackId, Name, UnitPrice,
       LEAD(UnitPrice) OVER (ORDER BY TrackId) AS 下首价格
FROM Track
ORDER BY TrackId
LIMIT 5;
```

**输出**：

| TrackId | Name | UnitPrice | 下首价格 |
|---|---|---|---|
| 1 | For Those About To Rock (We Salute You) | 0.99 | 0.99 |
| 2 | Balls to the Wall | 0.99 | 0.99 |
| 3 | Fast As a Shark | 0.99 | 0.99 |
| 4 | Restless and Wild | 0.99 | 0.99 |
| 5 | Princess of the Dawn | 0.99 | 0.99 |

> **LAG / LEAD 记忆法**：LAG 是"落后/回看"→ 前面的行；LEAD 是"领先/前看"→ 后面的行。两者都靠 `ORDER BY` 决定"前后"的方向，所以 `ORDER BY` 一定不能漏。

---

## 四、聚合类：SUM / AVG OVER（累计与移动平均）

这是窗口函数最强大的地方：把 `SUM`、`AVG`、`COUNT`、`MAX`、`MIN` 放进 `OVER()`，就变成"累计"或"移动"计算。

### 4.1 SUM OVER：累计求和

**作用**：逐行累加，得到"到当前行为止的总和"。这就是之前二八法则分析里 `累计收入` 的算法。

**语法**：

```sql
SUM(列名) OVER (PARTITION BY 分组列 ORDER BY 排序列)
```

**实例**：客户 1 的订单，按时间顺序看累计消费。

```sql
SELECT CustomerId, InvoiceDate, Total,
       ROUND(SUM(Total) OVER (PARTITION BY CustomerId ORDER BY InvoiceDate), 2) AS 累计
FROM Invoice
WHERE CustomerId = 1
ORDER BY InvoiceDate;
```

**输出**：

| InvoiceDate | Total | 累计 |
|---|---|---|
| 2022-03-11 | 3.98 | 3.98 |
| 2022-06-13 | 3.96 | 7.94 |
| 2022-09-15 | 5.94 | 13.88 |
| 2023-05-06 | 0.99 | 14.87 |
| 2024-10-27 | 1.98 | 16.85 |
| 2024-12-07 | 13.86 | 30.71 |
| 2025-08-07 | 8.91 | 39.62 |

**怎么算的**：`7.94 = 3.98 + 3.96`，`13.88 = 3.98 + 3.96 + 5.94`……每一行都是"从第一行加到当前行"。最后一行 `39.62` 就是客户 1 的总消费。

> 如果去掉 `PARTITION BY CustomerId`，就变成全表所有订单的累计；如果去掉 `ORDER BY`，则每行都得到相同的总和（因为窗口内没有顺序，默认全部行）。**要累计，ORDER BY 必不可少。**

### 4.2 AVG OVER：移动平均

**作用**：配合帧子句，算"最近 N 行的平均值"，也就是移动平均线。

**帧子句语法**：

```sql
ROWS BETWEEN 起点 AND 终点
-- 常见写法：
-- ROWS BETWEEN 2 PRECEDING AND CURRENT ROW   → 含前 2 行 + 当前行（3 行窗口）
-- ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW → 从第一行到当前行（累计）
-- ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING   → 前 1 行 + 当前 + 后 1 行（居中窗口）
```

**实例**：按订单日期算"最近 3 笔（含自己）"的移动平均金额。

```sql
SELECT InvoiceId, InvoiceDate, Total,
       ROUND(AVG(Total) OVER (
           ORDER BY InvoiceDate
           ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 2) AS 移动均价
FROM Invoice
ORDER BY InvoiceDate
LIMIT 6;
```

**输出**：

| InvoiceId | InvoiceDate | Total | 移动均价 |
|---|---|---|---|
| 1 | 2021-01-01 | 1.98 | 1.98 |
| 2 | 2021-01-02 | 3.96 | 2.97 |
| 3 | 2021-01-03 | 5.94 | 3.96 |
| 4 | 2021-01-06 | 8.91 | 6.27 |
| 5 | 2021-01-11 | 13.86 | 9.57 |
| 6 | 2021-01-19 | 0.99 | 7.92 |

**怎么算的**：

- 第 1 行：只有自己 → `1.98`
- 第 2 行：`(1.98 + 3.96) / 2 = 2.97`
- 第 3 行：`(1.98 + 3.96 + 5.94) / 3 = 3.96`
- 第 4 行：窗口满 3 行，丢掉最早的 → `(3.96 + 5.94 + 8.91) / 3 = 6.27`
- 第 6 行：`(8.91 + 13.86 + 0.99) / 3 = 7.92`

看第 6 行：`13.86` 那笔大单虽然过去了，但仍在前 2 行的窗口里，所以均价被拉高，直到再往后一行它才会被"挤出"窗口。

---

## 五、首尾值：FIRST_VALUE / LAST_VALUE

### 5.1 FIRST_VALUE：取窗口第一行

**作用**：返回窗口内**第一行**的值。常用来"把某组的基准值贴到每一行"。

**实例**：把客户 2 的首单金额贴到他的每一笔订单上。

```sql
SELECT CustomerId, InvoiceDate, Total,
       ROUND(FIRST_VALUE(Total) OVER (
           PARTITION BY CustomerId ORDER BY InvoiceDate
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ), 2) AS 首单
FROM Invoice
WHERE CustomerId = 2
ORDER BY InvoiceDate;
```

**输出**：

| CustomerId | InvoiceDate | Total | 首单 |
|---|---|---|---|
| 2 | 2021-01-01 | 1.98 | 1.98 |
| 2 | 2021-02-11 | 13.86 | 1.98 |
| 2 | 2021-10-12 | 8.91 | 1.98 |
| 2 | 2023-05-19 | 1.98 | 1.98 |
| 2 | 2023-08-21 | 3.96 | 1.98 |

每一行的 `首单` 都是 `1.98`，也就是这个客户最早那笔订单的金额。

### 5.2 LAST_VALUE 的"默认帧陷阱"（重点避坑）

**作用**：返回窗口内**最后一行**的值。但这里有一个几乎人人都会踩的坑。

**先看错误写法**：只写 `ORDER BY`，不写完整帧子句。

```sql
SELECT InvoiceDate, Total,
       LAST_VALUE(Total) OVER (
           PARTITION BY CustomerId ORDER BY InvoiceDate
       ) AS 默认末值
FROM Invoice
WHERE CustomerId = 1
ORDER BY InvoiceDate;
```

**错误输出**：

| InvoiceDate | Total | 默认末值 |
|---|---|---|
| 2022-03-11 | 3.98 | 3.98 |
| 2022-06-13 | 3.96 | 3.96 |
| 2022-09-15 | 5.94 | 5.94 |
| 2023-05-06 | 0.99 | 0.99 |

**问题**：每一行的"末值"竟然等于它自己！原因是：一旦写了 `ORDER BY` 而没写帧子句，数据库默认帧是 `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`——也就是"从第一行到当前行"。对每一行来说，它自己就是当前窗口的最后一行，所以 `LAST_VALUE` 当然返回自己。

**正确写法**：显式指定完整帧，把窗口扩展到分组的最后一行。

```sql
SELECT InvoiceDate, Total,
       LAST_VALUE(Total) OVER (
           PARTITION BY CustomerId ORDER BY InvoiceDate
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS 正确末值
FROM Invoice
WHERE CustomerId = 1
ORDER BY InvoiceDate;
```

**正确输出**：

| InvoiceDate | Total | 正确末值 |
|---|---|---|
| 2022-03-11 | 3.98 | 8.91 |
| 2022-06-13 | 3.96 | 8.91 |
| 2022-09-15 | 5.94 | 8.91 |
| 2023-05-06 | 0.99 | 8.91 |
| 2024-10-27 | 1.98 | 8.91 |
| 2024-12-07 | 13.86 | 8.91 |
| 2025-08-07 | 8.91 | 8.91 |

现在每一行都正确返回了客户 1 最后一笔订单金额 `8.91`。

> **规则总结**：用 `FIRST_VALUE` / `LAST_VALUE` 且带 `ORDER BY` 时，为保险起见都加上完整帧 `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`，明确告诉数据库"窗口覆盖整个分组"。

---

## 六、分桶：NTILE

**作用**：把数据尽量均匀地切成 N 个桶，每行分配一个桶号（1 到 N）。常用于分层分析，比如"把客户分成高/中/低三档""算四分位数"。

**语法**：

```sql
NTILE(N) OVER (ORDER BY 排序列)
```

**实例**：把 59 个客户按总消费从高到低分成 4 档。

```sql
WITH cs AS (
    SELECT CustomerId, SUM(Total) AS s
    FROM Invoice
    GROUP BY CustomerId
)
SELECT CustomerId, ROUND(s, 2) AS 消费,
       NTILE(4) OVER (ORDER BY s DESC) AS 档位
FROM cs
ORDER BY 档位, s DESC
LIMIT 8;
```

**输出**：

| CustomerId | 消费 | 档位 |
|---|---|---|
| 6 | 49.62 | 1 |
| 26 | 47.62 | 1 |
| 57 | 46.62 | 1 |
| 45 | 45.62 | 1 |
| 46 | 45.62 | 1 |
| 24 | 43.62 | 1 |
| 28 | 43.62 | 1 |
| 37 | 43.62 | 1 |

`档位 = 1` 是消费最高的四分之一客户。如果总数不能被 N 整除，前面的桶会多分一行（这是标准行为）。

---

## 七、综合实战：一句话看懂多个函数协作

需求：**给每个客户按消费排名，标出档位，并算出他在全表的累计收入占比**。这一个查询里用了 CTE + 聚合 + 三种窗口函数：

```sql
WITH customer AS (
    SELECT CustomerId, SUM(Total) AS 客户收入
    FROM Invoice
    GROUP BY CustomerId
),
ranked AS (
    SELECT CustomerId, 客户收入,
           ROW_NUMBER() OVER (ORDER BY 客户收入 DESC) AS 排名,
           NTILE(4)     OVER (ORDER BY 客户收入 DESC) AS 档位,
           SUM(客户收入) OVER (ORDER BY 客户收入 DESC) AS 累计收入
    FROM customer
)
SELECT 排名, CustomerId, ROUND(客户收入, 2) AS 客户收入,
       档位,
       ROUND(累计收入, 2) AS 累计收入,
       ROUND(累计收入 / (SELECT SUM(Total) FROM Invoice), 4) AS 累计占比
FROM ranked
ORDER BY 排名
LIMIT 5;
```

**输出**：

| 排名 | CustomerId | 客户收入 | 档位 | 累计收入 | 累计占比 |
|---|---|---|---|---|---|
| 1 | 6 | 49.62 | 1 | 49.62 | 0.0213 |
| 2 | 26 | 47.62 | 1 | 97.24 | 0.0418 |
| 3 | 57 | 46.62 | 1 | 143.86 | 0.0618 |
| 4 | 45 | 45.62 | 1 | 189.48 | 0.0814 |
| 5 | 46 | 45.62 | 1 | 235.10 | 0.1009 |

**结构拆解**：

1. `customer` 这一层用 `GROUP BY` 把 412 行订单压成 59 行客户汇总（这一步不能用窗口函数替代）。
2. `ranked` 这一层在已经汇总好的 59 行上同时做排名、分档、累计——三个窗口函数各司其职。
3. 最外层用子查询 `(SELECT SUM(Total) FROM Invoice)` 拿到全局总收入 2328.60 作分母，算出累计占比。

这就是复杂 SQL 的核心组织方式：**一层只做一件事，下一层从上一层取数**。

---

## 八、常见错误与自查清单

### 8.1 把窗口函数和 GROUP BY 混在同一层

这是最隐蔽的错误——**不报错，但结果是错的**。错误写法：

```sql
-- 错误示范
SELECT CustomerId, Total, SUM(Total) OVER (ORDER BY Total DESC)
FROM Invoice
GROUP BY CustomerId;
```

`Total` 既不在 `GROUP BY` 里，也没被聚合，SQLite 会随便挑一笔订单的金额填进去；窗口函数再拿这些"随便挑的数"累加，结果毫无意义。

**正确做法**：分两层。先 `GROUP BY` 汇总，再用 CTE 包起来，在汇总结果上做窗口计算（见第七节）。

### 8.2 用 LAST_VALUE 不写完整帧

见 5.2 节。默认帧是"到当前行为止"，导致 `LAST_VALUE` 总返回自己。**加上完整帧 `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` 即可。**

### 8.3 忘记写 ORDER BY

- 排名、累计、LAG/LEAD 都依赖顺序，漏了 `ORDER BY` 结果就没意义。
- 只有"全表总和"这种不依赖顺序的场景，才可以省略。

### 8.4 混淆 ROW_NUMBER / RANK / DENSE_RANK

有并列时三者结果不同。记住：要不要并列同名次？要不要跳号？按 2.3 节的表选。

### 自查清单

- [ ] 需要跨行计算但不想合并行？→ 用窗口函数，不要用 GROUP BY
- [ ] 排名有并列吗？→ 选对 ROW_NUMBER / RANK / DENSE_RANK
- [ ] 要累计或前后取值？→ 检查 ORDER BY 是否写了、方向对不对
- [ ] 用了 FIRST_VALUE / LAST_VALUE？→ 加完整帧
- [ ] 结果数字异常小或大幅偏离预期？→ 检查是不是把聚合和窗口混在一层了

---

## 九、速查表

| 函数 | 作用 | 关键语法 | 典型场景 |
|------|------|---------|---------|
| `ROW_NUMBER()` | 连续不重复行号 | `OVER (PARTITION BY ... ORDER BY ...)` | 每组取 Top1、分页、去重 |
| `RANK()` | 并列同名次、跳号 | 同上 | 比赛排名 |
| `DENSE_RANK()` | 并列同名次、不跳号 | 同上 | 分数档位 |
| `LAG()` | 取前面第 N 行 | `LAG(col, n, default) OVER (...)` | 环比、与上次比较 |
| `LEAD()` | 取后面第 N 行 | `LEAD(col, n, default) OVER (...)` | 下一次、下一状态 |
| `SUM() OVER` | 累计求和 | 加 `ORDER BY` 成累计 | 累计收入、帕累托分析 |
| `AVG() OVER` | 移动平均 | 加 `ROWS BETWEEN ...` | 均线、滑动窗口 |
| `FIRST_VALUE()` | 窗口第一行值 | 建议加完整帧 | 取基准值贴回每行 |
| `LAST_VALUE()` | 窗口最后一行值 | **必须**加完整帧 | 取末值（注意陷阱） |
| `NTILE(N)` | 均分 N 桶 | `OVER (ORDER BY ...)` | 分层、分位数 |

---

## 元信息

- 目标读者：初级到中级的 SQL 使用者，正在做数据分析练习
- 前置知识：基本的 `SELECT` / `GROUP BY` / 聚合函数
- 技术栈版本：SQLite 3.25+（窗口函数最低版本）；示例库为 Chinook 音乐商店库
- 实例数据来源：本文全部示例均在 Chinook 库真实运行，输出为原始结果（金额单位：美元）
- 预计阅读时间：15 分钟
