# -*- coding: utf-8 -*-
"""在 HTML 中插入「五、帧子句」新章节，并重排后续章节编号。"""
import io, os, sys

HTML = r"D:/AI生成/数据分析作品集/03_Chinook音乐商店SQL/output/7e638c63-c508-4dad-9d75-4653980d60f7/stage2/formatted-窗口函数.html"

s = io.open(HTML, encoding="utf-8").read()
orig_len = len(s)

# ---------- 1. 原有章节重编号（从后往前，避免连锁） ----------
renames = [
    ("<h2>九、速查表</h2>", "<h2>十、速查表</h2>"),
    ("<h2>八、常见错误与自查清单</h2>", "<h2>九、常见错误与自查清单</h2>"),
    ("<h2>七、综合实战：一句话看懂多个函数协作</h2>", "<h2>八、综合实战：一句话看懂多个函数协作</h2>"),
    ("<h2>六、分桶：NTILE</h2>", "<h2>七、分桶：NTILE</h2>"),
    ("<h2>五、首尾值：FIRST_VALUE / LAST_VALUE</h2>", "<h2>六、首尾值：FIRST_VALUE / LAST_VALUE</h2>"),
    ("<h3>5.1 FIRST_VALUE：取窗口第一行</h3>", "<h3>6.1 FIRST_VALUE：取窗口第一行</h3>"),
    ("<h3>5.2 LAST_VALUE 的默认帧陷阱（重点避坑）</h3>", "<h3>6.2 LAST_VALUE 的默认帧陷阱（重点避坑）</h3>"),
    ("<h3>8.1 把窗口函数和 GROUP BY 混在同一层</h3>", "<h3>9.1 把窗口函数和 GROUP BY 混在同一层</h3>"),
    ("<h3>8.2 用 LAST_VALUE 不写完整帧</h3>", "<h3>9.2 用 LAST_VALUE 不写完整帧</h3>"),
    ("<h3>8.3 忘记写 ORDER BY</h3>", "<h3>9.3 忘记写 ORDER BY</h3>"),
    ("<h3>8.4 混淆 ROW_NUMBER / RANK / DENSE_RANK</h3>", "<h3>9.4 混淆 ROW_NUMBER / RANK / DENSE_RANK</h3>"),
]
missing = []
for a, b in renames:
    if a not in s:
        missing.append(a)
    s = s.replace(a, b, 1)

# ---------- 2. 新章节内容 ----------
NEW = """<h2>五、帧子句：窗口到底能看到哪几行</h2>
<p class="para">前面几章已经多次用到 <code class="inline">ROWS BETWEEN ... AND ...</code>，这一章把它单独讲透。它是窗口函数里最容易写、也最容易被忽略的部分——写错了不会报错，只会静悄悄地算错。</p>

<h3>5.1 先分清三层“范围”</h3>
<p class="para">初学时很容易把 PARTITION BY、ORDER BY 和帧子句混成一件事。其实它们各管一个维度，范围一层比一层窄，像三个套在一起的圆圈。</p>
<table class="data"><thead><tr><th>部件</th><th>划定的范围</th><th>是否随行变动</th><th>类比</th></tr></thead><tbody><tr><td>PARTITION BY</td><td>把整张表切成互不相干的组</td><td>静态</td><td>先分班</td></tr><tr><td>ORDER BY</td><td>决定组内谁先谁后</td><td>静态</td><td>再排队</td></tr><tr><td>帧子句</td><td>当前行在这一队里能看到哪几行</td><td><strong>随当前行滑动</strong></td><td>手电筒只照一段</td></tr></tbody></table>
<p class="note">&nbsp;&nbsp;关键区别：WHERE 是把数据一次性筛掉，筛完就固定；帧子句不删任何行，只是给每一行单独划一个“参与计算”的范围，而且这个范围随当前行一起移动——这正是“滑动窗口”这个名字的由来。</p>

<h3>5.2 五个边界词</h3>
<p class="no-indent"><strong>语法</strong>：帧子句写在 OVER() 的最后，用 BETWEEN 起点 AND 终点 描述。</p>
<pre class="code">函数名(列) OVER (
    PARTITION BY 分组列
    ORDER BY 排序列
    ROWS BETWEEN 起点 AND 终点    -- 帧子句
)</pre>
<p class="no-indent"><strong>起点和终点从下面五个词里挑</strong>：</p>
<table class="data"><thead><tr><th>边界词</th><th>含义</th></tr></thead><tbody><tr><td>UNBOUNDED PRECEDING</td><td>分组的第一行（往前到底）</td></tr><tr><td>N PRECEDING</td><td>当前行往前数第 N 行</td></tr><tr><td>CURRENT ROW</td><td>当前行自己</td></tr><tr><td>N FOLLOWING</td><td>当前行往后数第 N 行</td></tr><tr><td>UNBOUNDED FOLLOWING</td><td>分组的最后一行（往后到底）</td></tr></tbody></table>
<p class="no-indent"><strong>四种最常用的组合</strong>：</p>
<pre class="code">-- 只看当前行自己
ROWS BETWEEN CURRENT ROW AND CURRENT ROW

-- 累计：从第一行加到当前行
ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW

-- 移动平均：前 2 行 + 当前行，共 3 行
ROWS BETWEEN 2 PRECEDING AND CURRENT ROW

-- 整组：首尾都撑开，FIRST_VALUE / LAST_VALUE 必须用这个
ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING</pre>
<p class="note">&nbsp;&nbsp;简写提醒：<code class="inline">ROWS UNBOUNDED PRECEDING</code> 省略了 BETWEEN ... AND ...，它等价于终点为 CURRENT ROW。为免歧义，建议一律写全。</p>

<h3>5.3 不写帧子句，数据库会替你选一个</h3>
<p class="para">这是最隐蔽的坑：帧子句是可选的，但“不写”并不等于“整组”。数据库有两条默认规则。</p>
<table class="data"><thead><tr><th>写法</th><th>默认帧</th><th>实际效果</th></tr></thead><tbody><tr><td>有 ORDER BY，没写帧</td><td>RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW</td><td>从第一行到当前行（累计）</td></tr><tr><td>没写 ORDER BY，也没写帧</td><td>ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING</td><td>整个分组</td></tr><tr><td>自己写了帧</td><td>以你写的为准</td><td>—</td></tr></tbody></table>
<p class="para">理解这张表，就能解释一个看似矛盾的现象：同样是省略帧子句，为什么 SUM 的结果是对的，而 LAST_VALUE 的结果是错的？</p>
<ul>
<li><strong>SUM 没事</strong>：它的默认帧“从第一行到当前行”恰好就是累计想要的语义。</li>
<li><strong>LAST_VALUE 出事</strong>：它要取“帧内最后一行”，而默认帧的上界正好是当前行，于是它每次都返回自己。</li>
</ul>
<p class="warn">&nbsp;&nbsp;结论：凡是取首值、末值，或者需要“看到当前行之后的行”，都必须显式写完整帧。这一点的完整案例见下一章 6.2。</p>

<h3>5.4 ROWS 与 RANGE：最容易忽略的差别</h3>
<p class="para">帧类型有两个关键字，看起来只差一个字母，行为却完全不同。</p>
<table class="data"><thead><tr><th>关键字</th><th>按什么数</th><th>排序值相同的行怎么处理</th></tr></thead><tbody><tr><td>ROWS</td><td>按物理行数</td><td>按行逐个计算，互不影响</td></tr><tr><td>RANGE</td><td>按 ORDER BY 列的数值</td><td>值相同的行视为同一位置，整组一起进出</td></tr></tbody></table>
<p class="para">Chinook 的 Track 表刚好能把差异放大到刺眼。全表 3503 首曲子里，单价 0.99 的有 <strong>3290 首</strong>（合计 3257.10），单价 1.99 的有 213 首（合计 423.87）。</p>
<p class="no-indent"><strong>实例</strong>：按单价累计，对比两种帧类型。</p>
<pre class="code">SELECT TrackId, UnitPrice,
       SUM(UnitPrice) OVER (ORDER BY UnitPrice
           ROWS  BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS rows_累计,
       SUM(UnitPrice) OVER (ORDER BY UnitPrice
           RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS range_累计
FROM Track
ORDER BY UnitPrice, TrackId;</pre>
<p class="no-indent"><strong>输出（节选：0.99 组开头 3 行、0.99 组最后 1 行、1.99 组第 1 行）</strong>：</p>
<table class="data"><thead><tr><th>TrackId</th><th>UnitPrice</th><th>rows_累计</th><th>range_累计</th></tr></thead><tbody><tr><td>1</td><td>0.99</td><td>0.99</td><td>3257.10</td></tr><tr><td>2</td><td>0.99</td><td>1.98</td><td>3257.10</td></tr><tr><td>3</td><td>0.99</td><td>2.97</td><td>3257.10</td></tr><tr><td>3503</td><td>0.99</td><td>3257.10</td><td>3257.10</td></tr><tr><td>2819</td><td>1.99</td><td>3259.09</td><td>3680.97</td></tr></tbody></table>
<p class="para">第一行就暴露了差异：ROWS 老老实实加了 0.99，RANGE 却直接跳到 3257.10——它把 3290 首同为 0.99 的曲子一次性全包进来了。</p>
<ul>
<li><strong>0.99 组最后一行两者相等</strong>（都是 3257.10），因为 ROWS 此时也刚好加完了整组。</li>
<li><strong>跨到 1.99 时又分叉</strong>：ROWS 只加一首（3259.09），RANGE 把 213 首同价曲子整组加上（3257.10 + 423.87 = 3680.97）。</li>
</ul>
<p class="note">&nbsp;&nbsp;实用建议：日常默认用 ROWS，它的行为直观可控。只有在明确需要“按值分组”的语义时（比如按分数段累计人数）才用 RANGE。两者在排序值无重复时结果相同，一旦有重复就会分道扬镳。</p>

<h3>5.5 三个直接抄的模板</h3>
<pre class="code">-- 模板一：累计（从头到当前行）
SUM(金额) OVER (
    PARTITION BY 分组列 ORDER BY 排序列
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
)

-- 模板二：N 期移动平均（前 N-1 行 + 当前行）
AVG(金额) OVER (
    ORDER BY 排序列
    ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
)

-- 模板三：取首值 / 末值（必须撑开整帧）
FIRST_VALUE(金额) OVER (
    PARTITION BY 分组列 ORDER BY 排序列
    ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
)</pre>
<p class="para">记住一句话就够了：帧子句不决定算什么，只决定拿哪些行参与计算。而它划定的范围是活的，会跟着当前行一起滑动。</p>

"""

anchor = "<h2>六、首尾值：FIRST_VALUE / LAST_VALUE</h2>"
if anchor not in s:
    print("ANCHOR NOT FOUND"); sys.exit(1)
s = s.replace(anchor, NEW + anchor, 1)

# ---------- 3. 速查表补一行 ----------
old_row = "<tr><td>NTILE(N)</td>"
new_row = "<tr><td>帧子句</td><td>限定窗口看到哪几行</td><td>ROWS BETWEEN 起点 AND 终点</td><td>累计、移动平均、首尾值</td></tr><tr><td>NTILE(N)</td>"
if old_row in s:
    s = s.replace(old_row, new_row, 1)

# ---------- 4. 常见错误补一条 ----------
err_anchor = "<h3>9.4 混淆 ROW_NUMBER / RANK / DENSE_RANK</h3>"
new_err = """<h3>9.5 把 ROWS 和 RANGE 混为一谈</h3>
<p class="para">两者只在排序值有重复时才分叉，平时测试很容易蒙对，一上生产数据就翻车。涉及累计时默认写 ROWS，并确认排序值是否有大量重复——Chinook 里 3290 首同价曲子，就是 RANGE 会把结果瞬间放大的典型场景。</p>
"""
if err_anchor in s:
    s = s.replace(err_anchor, err_anchor + new_err, 1)

io.open(HTML, "w", encoding="utf-8").write(s)
print("OK: %d -> %d bytes" % (orig_len, len(s)))
print("missing anchors:", missing if missing else "none")
