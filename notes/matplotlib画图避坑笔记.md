# matplotlib 画图避坑笔记

> 起因：Chinook 项目画 60 个月收入趋势，60 个数字全标、60 个刻度全显示，图糊成一片。
> 这份笔记把踩过的坑和修法固定下来，下次画图直接查。

---

## 0. 第一原则：先减数量，再谈美化

图的作用是**讲趋势**，不是**存数字**。数字交给表格。

新手最常做的事：把每个点的值都标上去、把每个刻度都显示出来、再调颜色调粗细——**在错误的前提上做美化，越调越乱**。

三个"减"：

| 减什么 | 从 → 到 | 手段 |
|---|---|---|
| 刻度数量 | 60 个 → 10 个 | `plt.xticks(idx, labels)` 双参数 |
| 标注数量 | 60 个 → 2 个（极值） | `idxmax()` / `idxmin()` |
| 线条/颜色 | 5 种颜色 → 1 主 + 1 强调 | 只给需要强调的点换色 |

判断标准：**一秒钟能看懂这张图在说什么吗？** 看不懂就是信息太多，不是设计不够。

---

## 1. 第一步永远是中文字体

不设的话中文全是方块（`□□□`）。

```python
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']   # Windows 自带
plt.rcParams['axes.unicode_minus'] = False              # 负号不显示成方块
```

本机可用的中文字体：`Microsoft YaHei`、`SimHei`、`SimSun`、`DengXian`、`KaiTi`。

macOS 换成 `PingFang SC`，Linux 换成 `Noto Sans CJK SC`。

---

## 2. 八个必会 API

### 2.1 `idxmax()` / `idxmin()` —— 返回行号，不是值

```python
d['月收入'].max()     # 52.62   ← 最大值本身
d['月收入'].idxmax()  # 12      ← 最大值在第 12 行
d['月份'][12]         # '2022-01'
```

**为什么定位标注必须用它**：`annotate` 的坐标参数要的是"x 轴位置"。x 轴是字符串类别时，位置就是 0、1、2…，所以要用**行号**定位。传 `52.62` 进去，matplotlib 会当成"第 52.62 个月"，跑到图外。

> 记忆：`max()` 拿值，`idxmax()` 拿地址。

### 2.2 `mode()[0]` —— 众数后面为什么加 `[0]`

```python
d['月收入'].mode()      # 返回 Series: 0    37.62
d['月收入'].mode()[0]   # 返回数字: 37.62
```

众数**可能有并列**（两个值出现次数相同），所以 pandas 返回 Series 而不是单值。`[0]` 取第一个。

### 2.3 `.values[idx]` —— 按位置取，不按标签

```python
d['月份'][[0, 6, 12]]          # Series 的 [] 优先按「标签」找
d['月份'].values[[0, 6, 12]]   # ndarray 的 [] 按「位置」找，永远安全
```

两者在索引恰好是 0..59 时结果一样，**但 `groupby` 聚合后索引会变成国家名/月份名，前者直接 `KeyError`**。加 `.values` 一劳永逸。

### 2.4 `plt.xticks(位置, 标签)` —— 两个参数才管用

```python
plt.xticks(rotation=45)               # ✗ 只是把 60 个标签转个身
plt.xticks(idx, labels, rotation=45)  # ✓ 只显示 idx 指定的 10 个
```

```python
n = len(d)
idx = list(range(0, n, 6))                       # [0,6,12,...,54]
plt.xticks(idx, d['月份'].values[idx], rotation=45, ha='right', fontsize=9)
```

`rotation=45` 必须配 `ha='right'`，否则标签尾部会插进坐标轴。

### 2.5 `textcoords='offset points'` + `xytext` —— 标注的坐标系

```python
plt.annotate('最高 52.62',
             (12, 52.62),                # ① 锚点：数据坐标
             textcoords='offset points',  # ② 单位切成「磅」，原点移到锚点
             xytext=(12, 2))              # ③ 从锚点向右 12 磅、向上 2 磅
```

| 参数 | 作用 |
|---|---|
| 第二个位置参数 | 锚点，用数据坐标 |
| `textcoords='offset points'` | 坐标系切成磅，原点在锚点 |
| `xytext=(dx, dy)` | 相对锚点的偏移，单位磅（1 磅 ≈ 1/72 英寸） |

**好处**：缩放、改 `ylim` 都不影响标注与点的相对距离。不写 `textcoords` 时 `xytext=(12, 2)` 里的 2 就是"2 元"，点一放大标注就飞了。

### 2.6 `ha` / `va` —— 文字从哪个角长出来

```python
ha='left'    # 文字左边缘贴住指定点 → 向右延伸
ha='right'   # 文字右边缘贴住指定点 → 向左延伸
va='center'  # 垂直中线对齐
va='bottom'  # 文字底边对齐
```

- `ha` = horizontal alignment（left / center / right）
- `va` = vertical alignment（top / center / bottom）

**实战**：最高点往右上标（`ha='left'`），最低点往左上标（`ha='right'`），文字就不会跑出坐标轴。

### 2.7 `axhline` —— 横贯全图的参考线

```python
plt.axhline(37.62, color='#4a6fa5', ls='--', lw=1.2, label='常态基线')
```

对比 `plt.plot([0, 60], [37.62, 37.62])`——效果一样但要手写端点。`axhline` 不管 x 范围，改数据不用改代码。

同类：`axvline`（竖线）、`axhspan`（横带）。

### 2.8 `ylim` —— 手动留白，给标注腾地方

```python
plt.ylim(d['月收入'].min() - 2.5, d['月收入'].max() + 4)
```

不写的话 matplotlib 自动算边界，**最高点会贴着顶框，标注被切掉**。上下留的不一样多（2.5 / 4），因为上方要放文字、下方只放刻度。

---

## 3. 三个可直接抄的模板

### 模板 A：时间趋势（折线 + 基线 + 极值标注）

```python
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(figsize=(13, 5.5))        # 横向 13 寸，60 个点才不挤
ax.plot(d['月份'], d['月收入'], color='#e07b00', lw=1.9,
        marker='o', ms=4.5, mfc='white', mew=1.3, label='月收入')

base = d['月收入'].mode()[0]                      # 用众数当基线
ax.axhline(base, color='#4a6fa5', ls='--', lw=1.3, label=f'常态基线 {base:.2f} 元')
ax.fill_between(range(len(d)), d['月收入'], base,
                where=(d['月收入'] > base), color='#e07b00', alpha=0.14)
ax.fill_between(range(len(d)), d['月收入'], base,
                where=(d['月收入'] < base), color='#5b8dd6', alpha=0.16)

n = len(d)
idx = list(range(0, n, 6))                        # 每半年一个刻度
ax.set_xticks(idx)
ax.set_xticklabels(d['月份'].values[idx], rotation=45, ha='right', fontsize=8.5)

imax, imin = d['月收入'].idxmax(), d['月收入'].idxmin()
ax.annotate(f"最高 {d['月份'][imax]}　{d['月收入'][imax]:.2f}",
            (imax, d['月收入'][imax]), textcoords='offset points',
            xytext=(12, 2), ha='left', va='center',
            fontsize=9.5, color='#8a4b00', fontweight='bold')
ax.annotate(f"最低 {d['月份'][imin]}　{d['月收入'][imin]:.2f}",
            (imin, d['月收入'][imin]), textcoords='offset points',
            xytext=(12, 8), ha='left', va='bottom',
            fontsize=9.5, color='#1f4e79', fontweight='bold')

ax.set_ylim(d['月收入'].min() - 2.5, d['月收入'].max() + 4)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)               # 去掉顶/右框，减轻视觉噪音
ax.grid(axis='y', ls=':', color='#dddddd', lw=0.8)
ax.set_axisbelow(True)                            # 网格画在数据下面
ax.legend(loc='upper left', frameon=True, framealpha=0.92,
          edgecolor='#dddddd', fontsize=9)
ax.set_title('每月收入趋势：60 个月里 43 个月纹丝不动', fontsize=15, pad=12)
ax.set_xlabel('月份'); ax.set_ylabel('收入（元）')
plt.tight_layout()
```

### 模板 B：分类对比（横向条形 + 排序）

分类名长的时候（国家名、品类名）用横向条形，比竖着挤更好读。

```python
top = df.nlargest(10, '收入').sort_values('收入')   # 先排序，否则条形顺序乱
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(top['国家'], top['收入'], color='#c3d5e8', height=0.7)
bars[-1].set_color('#f2a33c')                      # 只高亮第一名

for b, v in zip(bars, top['收入']):
    ax.text(v + max(top['收入']) * 0.01, b.get_y() + b.get_height() / 2,
            f'{v:,.0f}', va='center', fontsize=9)

ax.set_xlim(0, max(top['收入']) * 1.15)            # 给数字标签留空间
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(axis='x', ls=':', color='#dddddd', lw=0.8)
ax.set_axisbelow(True)
```

### 模板 C：占比（用条形，不用饼图）

饼图超过 4 块就看不出差别，人眼比较长度比比较角度准得多。

```python
top = df.sort_values('占比', ascending=True)
fig, ax = plt.subplots(figsize=(9, 4.5))
bars = ax.barh(top['类别'], top['占比'], color='#c3d5e8', height=0.65)
bars[-1].set_color('#f2a33c')

for b, v in zip(bars, top['占比']):
    ax.text(v + 0.5, b.get_y() + b.get_height() / 2, f'{v:.1f}%',
            va='center', fontsize=9)

ax.set_xlim(0, max(top['占比']) * 1.18)
ax.set_xlabel('占比（%）')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
```

---

## 4. 配色：一主一强调一灰

| 角色 | 色值 | 用在哪 |
|---|---|---|
| 主数据 | `#e07b00`（橙） | 折线、主要柱子 |
| 强调 | `#f2a33c`（浅橙） | 异常点、第一名 |
| 常规 | `#c3d5e8`（灰蓝） | 背景柱子、非重点 |
| 参考线 | `#4a6fa5`（深蓝） | 基线、均值线 |
| 文字 | `#555555` / `#8a4b00` | 说明 / 标注 |

**三条规则**：
1. 一张图最多 **2 个彩色 + 1 个灰**
2. 颜色用来**区分含义**，不是用来让图好看（`color='orange'` 那种随机色不算配色）
3. 同一含义在图与图之间保持同色（"高于基线"永远是橙，"低于"永远是蓝）

---

## 5. 发布前自查清单

- [ ] 中文没变方块？（`rcParams` 设了字体）
- [ ] x 轴刻度 ≤ 12 个？
- [ ] 图上的数字标注 ≤ 5 个？
- [ ] 最高/最低点有没有被边框切掉？（`ylim` 留白）
- [ ] 标注有没有互相重叠？
- [ ] 顶/右两条框线去掉了？（`spines`）
- [ ] 网格线在数据下面？（`set_axisbelow(True)`）
- [ ] 有标题吗？标题说的是**结论**还是"XX图"？
  - ✗ "每月收入趋势"
  - ✓ "60 个月里 43 个月纹丝不动"

最后一条最容易被忽略：**标题写结论，读者不用看图就懂了一半**。

---

## 6. 常见报错速查

| 报错 | 原因 | 修法 |
|---|---|---|
| 中文变方块 | 没设字体 | `rcParams['font.sans-serif']` |
| 负号变方块 | 没设 unicode_minus | `rcParams['axes.unicode_minus'] = False` |
| `KeyError: 0` | Series 用位置索引 | 加 `.values` |
| `ValueError: x and y must be same length` | 两个序列长度不一致 | 检查 `len()` |
| 标注跑到图外 | 用了数据坐标做偏移 | 加 `textcoords='offset points'` |
| 标注被边框切掉 | 没留白 | `ylim(min-2, max+4)` |
| 图太挤 | figsize 太小 | 60 个点用 `(13, 5.5)` |
| 刻度标签重叠 | 全显示了 | `xticks(idx, labels)` 减数量 |

---

## 7. 真实案例：从糊到清

**原始代码（问题版）**

```python
plt.figure(figsize=(10, 6))
plt.plot(monthly_revenue['月份'], monthly_revenue['月收入'], marker='o', color='orange')
plt.xticks(rotation=45)                              # 60 个标签全显示
for x, y in zip(monthly_revenue['月份'], monthly_revenue['月收入']):
    print(x, y)
    plt.text(x, y, str(y), ha='center', va='bottom', fontsize=10)   # 60 个数字全标
```

**三处改动**

| 改动 | 前 | 后 |
|---|---|---|
| 刻度 | `xticks(rotation=45)` | `xticks(idx, labels, rotation=45)` |
| 标注 | 60 个 `plt.text` | 2 个 `annotate`（极值） |
| 尺寸 | `figsize=(10, 6)` | `figsize=(13, 5.5)` |

**加上基线和填充色**后，从"60 个数字堆在一起"变成"一眼看出 43 个月停在 37.62"。

---

## 8. 一句总结

> **先问这张图要让读者看见什么，再决定画什么、标什么。**
> 想让读者看见"没有波动"，就别标 60 个数字——标得越多，越看不见。
