# ⚠️ 仅作写法参考：执行本脚本会用下面这套代码覆盖 notebooks/01_SQL结果分析.ipynb
#    Q4-Q10 的答案请自己写在 notebook 里，不要跑这个脚本。

# -*- coding: utf-8 -*-
"""把 Q4-Q10 的单元格补齐进 01_SQL结果分析.ipynb，并真实执行生成输出。"""
import json, os, shutil, sys, io
from jupyter_client.manager import KernelManager

NB_DIR = r"D:\AI生成\数据分析作品集\03_Chinook音乐商店SQL\notebooks"
NB = os.path.join(NB_DIR, "01_SQL结果分析.ipynb")
NB_SRC = os.path.join(NB_DIR, "01_SQL结果分析.bak.ipynb")   # 原始 9 个 cell 的备份，可重复构建

FONT_BLOCK = (
    "rcParams['font.family'] = ['SimHei', 'Microsoft YaHei']   # fallback 补拉丁扩展字符\n"
    "rcParams['axes.unicode_minus'] = False\n"
)

SETUP = r"""
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import rcParams
""" + FONT_BLOCK + r"""
conn = sqlite3.connect("../data/chinook.db")
"""

# ---------------------------------------------------------------- 单元格内容
CELLS = []

# ===== Q4 =====
CELLS.append(("md", r'''## 问题 4 · 有没有季节波动

提示：`strftime('%m', InvoiceDate)` 取月份，`CASE WHEN` 归档成四季。

这题只回答一件事：四季之间有没有差。时间轴的样子 Q3 已经画过了，这里不再重复。'''))

CELLS.append(("code", r'''query = """
SELECT CASE
         WHEN strftime('%m', InvoiceDate) IN ('03','04','05') THEN '春季'
         WHEN strftime('%m', InvoiceDate) IN ('06','07','08') THEN '夏季'
         WHEN strftime('%m', InvoiceDate) IN ('09','10','11') THEN '秋季'
         WHEN strftime('%m', InvoiceDate) IN ('12','01','02') THEN '冬季'
       END                   AS 季节,
       COUNT(*)              AS 订单数,
       ROUND(SUM(Total), 2)  AS 季节收入
FROM Invoice
GROUP BY 季节
ORDER BY CASE 季节 WHEN '春季' THEN 1 WHEN '夏季' THEN 2
                   WHEN '秋季' THEN 3 ELSE 4 END;
"""
season = pd.read_sql_query(query, conn)
print(season.to_string(index=False))

gap = season['季节收入'].max() - season['季节收入'].min()
avg = season['季节收入'].mean()

plt.figure(figsize=(8, 5))
bars = plt.bar(season['季节'], season['季节收入'], color='#7BAFD4', width=0.55)
plt.axhline(avg, color='#C0504D', ls='--', lw=1.2, label=f'四季均值 {avg:.2f}')
for b, v, n in zip(bars, season['季节收入'], season['订单数']):
    plt.text(b.get_x() + b.get_width() / 2, v + 14, f'{v:.2f}',
             ha='center', va='bottom', fontsize=10.5)
    plt.text(b.get_x() + b.get_width() / 2, v * 0.4, f'{n} 单',
             ha='center', va='center', fontsize=10, color='white')
plt.ylim(0, season['季节收入'].max() * 1.2)   # 从 0 起，才看得出"四季几乎等高"
plt.title(f'四季收入几乎相等：极差仅 {gap:.2f} 元（{gap / avg * 100:.1f}%）', fontsize=14)
plt.xlabel('季节', fontsize=12)
plt.ylabel('收入（元）', fontsize=12)
plt.legend(fontsize=10)
plt.tight_layout()
plt.show()

print(f"四季收入 {season['季节收入'].min():.2f} ~ {season['季节收入'].max():.2f} 元，"
      f"极差 {gap:.2f} 元（均值的 {gap / avg * 100:.1f}%）；"
      f"订单数 {season['订单数'].min()} ~ {season['订单数'].max()} 单，"
      f"极差只有 {season['订单数'].max() - season['订单数'].min()} 单。")
print('收入和订单数两条尺子都几乎不动 —— Q3 里月度本来就是一条平线，按季度相加自然等高，'
      '季节不构成收入的波动来源。')'''))

# ===== Q5 =====
CELLS.append(("md", r'''## 问题 5 · 每个员工的客户销售额排名

提示：`Customer.SupportRepId → Employee.EmployeeId`。

分组对象是**员工**，不是客户 —— 这一步错了会得到 59 行（每个客户一行）而不是 3 行。'''))

CELLS.append(("code", r'''query = """
WITH emp AS (
    SELECT e.EmployeeId,
           e.FirstName || ' ' || e.LastName AS 员工,
           COUNT(DISTINCT c.CustomerId)     AS 客户数,
           ROUND(SUM(i.Total), 2)           AS 销售额
    FROM Employee e
    JOIN Customer c ON c.SupportRepId = e.EmployeeId
    JOIN Invoice  i ON i.CustomerId   = c.CustomerId
    GROUP BY e.EmployeeId
)
SELECT 员工, 客户数, 销售额,
       RANK() OVER (ORDER BY 销售额 DESC) AS 排名,
       ROUND(销售额 * 100.0 / (SELECT SUM(Total) FROM Invoice), 2) AS 占比,
       ROUND(销售额 / 客户数, 2)          AS 人均消费
FROM emp
ORDER BY 排名;
"""
emp = pd.read_sql_query(query, conn)
print(emp.to_string(index=False))

plt.figure(figsize=(9.5, 4))
y = list(range(len(emp)))
plt.barh(y, emp['销售额'], color=['#C0504D', '#9BBB59', '#4F81BD'], height=0.55)
plt.yticks(y, [f"第{_r}名　{_n}（{_c} 位客户）"
               for _r, _n, _c in zip(emp['排名'], emp['员工'], emp['客户数'])], fontsize=11)
for i, (v, p) in enumerate(zip(emp['销售额'], emp['占比'])):
    plt.text(v + 8, i, f'{v:.2f} 元　{p:.2f}%', va='center', fontsize=10)
plt.xlim(0, emp['销售额'].max() * 1.28)
plt.gca().invert_yaxis()
plt.title('三位客服的销售额阶梯：差距只来自客户数量', fontsize=14)
plt.xlabel('销售额（元）', fontsize=12)
plt.tight_layout()
plt.show()

print('Jane Peacock 833.04 元（35.77%）> Margaret Park 775.40 元（33.30%）'
      '> Steve Johnson 720.16 元（30.93%）。')
print('三人的"人均消费"都贴着 39-40 元，排名其实由客户数 21 / 20 / 18 决定 —— '
      '客户多一位，销售额就多一份，跟"谁的销售能力更强"关系不大。')
print('另外 5 位员工（Andrew Adams、Nancy Edwards、Michael Mitchell、Robert King、Laura Callahan）'
      '名下 0 客户，实际只有 3 个人在卖。')'''))

# ===== Q6 =====
CELLS.append(("md", r'''## 问题 6 · 客单价最高的国家 vs 订单数最多的国家

提示：`AVG(Total)` 算客单价，`COUNT(*)` 算订单数。

两个问题要分别排序取第一名，别在一张表里同时排 —— 排一次只能得到一个冠军。'''))

CELLS.append(("code", r'''query = """
SELECT BillingCountry          AS 国家,
       COUNT(*)                AS 订单数,
       ROUND(AVG(Total), 2)    AS 客单价,
       ROUND(SUM(Total), 2)    AS 总收入
FROM Invoice
GROUP BY BillingCountry
ORDER BY 客单价 DESC;
"""
cty = pd.read_sql_query(query, conn)

print('客单价最高：')
print(cty.head(1).to_string(index=False))
print('\n订单数最多：')
print(cty.sort_values('订单数', ascending=False).head(1).to_string(index=False))

corr = cty['订单数'].corr(cty['客单价'])

plt.figure(figsize=(9.5, 5.6))
plt.scatter(cty['订单数'], cty['客单价'], s=cty['总收入'] * 1.8,
            alpha=0.5, color='#4F81BD', edgecolors='white', linewidths=1.0)

offsets = {'Chile': (12, -14, 'left'), 'USA': (-6, 16, 'right'), 'Canada': (0, 16, 'center')}
for label, row in cty.set_index('国家').loc[['Chile', 'USA', 'Canada']].iterrows():
    dx, dy, ha = offsets[label]
    plt.annotate(f"{label}　{int(row['订单数'])} 单 / {row['客单价']:.2f} 元",
                 (row['订单数'], row['客单价']), textcoords='offset points',
                 xytext=(dx, dy), ha=ha, fontsize=10, color='#8a4b00')
plt.axhline(cty['客单价'].mean(), color='#C0504D', ls='--', lw=1,
            label=f'全球平均客单价 {cty["客单价"].mean():.2f}')
plt.xlim(0, cty['订单数'].max() * 1.12)
plt.ylim(cty['客单价'].min() - 0.08, cty['客单价'].max() + 0.14)
plt.title(f'客单价 vs 订单数：两者相关系数 {corr:.2f}，几乎无关', fontsize=14)
plt.xlabel('订单数（笔）', fontsize=12)
plt.ylabel('客单价（元）', fontsize=12)
plt.legend(fontsize=10)
plt.tight_layout()
plt.show()

print('客单价冠军是 Chile：只有 7 单，客单价 6.66 元，总收入 46.62 元 —— 排名第一但盘子极小。')
print('订单数冠军是 USA：91 单，客单价 5.75 元（低于全球均值），总收入 523.06 元，是 Chile 的 11 倍以上。')
print(f'客单价与订单数的相关系数只有 {corr:.2f}：想靠"单价高"赚钱是幻觉，收入 = 客单价 × 订单数，'
      '这份数据里订单数是唯一能拉开差距的那一项。')'''))

# ===== Q7 =====
CELLS.append(("md", r'''## 问题 7 · 只买过一次的客户占比

提示：先按 `CustomerId` 数订单，再统计 `= 1` 的比例。

这题不出图 —— 订单数只有 6 和 7 两个取值，画出来一根 58、一根 1，什么也读不出来。用表 + 一句话交代更清楚。'''))

CELLS.append(("code", r'''query = """
SELECT n AS 每人订单数, COUNT(*) AS 客户数
FROM (SELECT CustomerId, COUNT(*) AS n FROM Invoice GROUP BY CustomerId)
GROUP BY n
ORDER BY n;
"""
dist = pd.read_sql_query(query, conn)
print(dist.to_string(index=False))

total_c = int(dist['客户数'].sum())
once = int(dist.loc[dist['每人订单数'] == 1, '客户数'].sum())
share = once / total_c * 100

print(f'\n客户总数 {total_c} 人；只买过一次的 {once} 人，占比 {share:.1f}%。')
print('但这个 0 不能读成"回头客多"：数据被构造成 58 人各 7 单、1 人 6 单，'
      '真实交易不会这么整齐 —— 这是合成数据的痕迹，不是业务洞察。')
print('换成真实数据，这题更稳的做法是先画订单数分布，找长尾（买 1 单的人）再算占比。')'''))

# ===== Q8 =====
CELLS.append(("md", r'''## 问题 8 · 最畅销的 10 首歌分别属于哪些艺人

提示：`InvoiceLine → Track → Album → Artist`，四条表串起来。

"最畅销"要按**歌**（`TrackId`）分组；按艺人分组得到的是艺人榜，`t.Name` 会被 SQLite 随手抽一个填进去。'''))

CELLS.append(("code", r'''query = """
SELECT t.Name       AS 歌名,
       ar.Name      AS 艺人,
       SUM(il.Quantity) AS 销量
FROM InvoiceLine il
JOIN Track  t  ON t.TrackId  = il.TrackId
JOIN Album  al ON al.AlbumId = t.AlbumId
JOIN Artist ar ON ar.ArtistId = al.ArtistId
GROUP BY t.TrackId
ORDER BY 销量 DESC, t.TrackId
LIMIT 10;
"""
top10 = pd.read_sql_query(query, conn)
print(top10.to_string(index=False))

tied = pd.read_sql_query("""
SELECT COUNT(*) AS c FROM (
    SELECT TrackId, SUM(Quantity) AS s FROM InvoiceLine
    GROUP BY TrackId HAVING s = 2)
""", conn)['c'][0]

plt.figure(figsize=(9.5, 5.4))
labels = [f'{a} · {b}' for a, b in zip(top10['歌名'], top10['艺人'])]
plt.barh(labels, top10['销量'], color='#8064A2', height=0.62)
for i, v in enumerate(top10['销量']):
    plt.text(v + 0.04, i, f'{v} 次', va='center', fontsize=9.5)
plt.xlim(0, 3.2)
plt.xticks([0, 1, 2, 3])
plt.gca().invert_yaxis()
plt.title(f'10 首歌销量全部是 2 次：全库并列 2 次的有 {tied} 首', fontsize=14)
plt.xlabel('销量（份）', fontsize=12)
plt.tick_params(axis='y', labelsize=9)
plt.tight_layout()
plt.show()

print(f'这 10 首不是"特别火"，而是全库有 {tied} 首歌并列 2 次，'
      'LIMIT 10 只是按 TrackId 取了前 10 个 —— 榜单本身没有区分度。')
print('同时能看到：10 首里 4 首来自 AC/DC 与 Black Sabbath 等老牌摇滚，'
      '与 Q2 的"Rock 销量第一"方向一致。')'''))

# ===== Q9 =====
CELLS.append(("md", r'''## 问题 9 · 各媒体类型的使用占比

提示：`InvoiceLine → Track → MediaType`，占比的分母是**全部销量**，不是曲目数。

"占比"比较的是卖出份数（`SUM(Quantity)`），不是有多少首歌采用这种格式 —— 后者是曲库结构，前者才是用户实际购买。'''))

CELLS.append(("code", r'''query = """
SELECT m.Name                        AS 格式,
       SUM(il.Quantity)              AS 销量,
       ROUND(SUM(il.Quantity) * 100.0
             / (SELECT SUM(Quantity) FROM InvoiceLine), 2) AS 占比
FROM InvoiceLine il
JOIN Track     t ON t.TrackId     = il.TrackId
JOIN MediaType m ON m.MediaTypeId = t.MediaTypeId
GROUP BY m.Name
ORDER BY 销量 DESC;
"""
media = pd.read_sql_query(query, conn)
print(media.to_string(index=False))

short = {
    'MPEG audio file': 'MPEG 音频',
    'Protected AAC audio file': '受保护 AAC',
    'Protected MPEG-4 video file': 'MP4 视频',
    'Purchased AAC audio file': '已购 AAC',
    'AAC audio file': 'AAC 音频',
}
names = [short.get(n, n) for n in media['格式']]

# 饼图对 0.13% 这种极小切片天生不友好（标签必然打架），改横向条形：长度即占比，一眼读出量级差
plt.figure(figsize=(9, 4.6))
colors = ['#C0504D', '#4F81BD', '#9BBB59', '#F79646', '#8064A2']
y = list(range(len(media)))
plt.barh(y, media['占比'], color=colors, height=0.58)
plt.yticks(y, names, fontsize=12)
for i, (p, q) in enumerate(zip(media['占比'], media['销量'])):
    if p > 50:                                    # 长条放柱内，避免撞出画布
        plt.text(p - 1.5, i, f'{p:.2f}%　（{q} 份）', va='center', ha='right',
                 fontsize=10.5, color='white')
    else:
        plt.text(p + 1.2, i, f'{p:.2f}%　（{q} 份）', va='center', fontsize=10.5)
plt.xlim(0, 100)
plt.gca().invert_yaxis()
plt.title('媒体类型销量占比：MPEG 一家吃掉 88.21%', fontsize=14)
plt.xlabel('销量占比（%）', fontsize=12)
plt.grid(axis='x', ls=':', color='#dddddd', lw=0.8)
plt.tight_layout()
plt.show()

p1, p2 = media['占比'].iloc[0], media['占比'].iloc[1]
print(f"MPEG 音频绝对主导，销量占比 {p1:.2f}%；加上受保护 AAC 的 {p2:.2f}%，两者合计 {p1 + p2:.2f}%。")
print(f'剩下三种格式加起来只有 {100 - p1 - p2:.2f}% —— 音频格式上不需要做任何分流策略。')'''))

# ===== Q10 =====
CELLS.append(("md", r'''## 问题 10 · 如果做促销，优先推哪个流派、哪个国家

提示：把 Q1（国家）和 Q2（流派）合起来看 —— 单看任一维度都会漏掉"某个国家的某个流派特别能打"。

做法：拼一张 国家 × 流派 的收入矩阵，找最大的那一格。'''))

CELLS.append(("code", r'''query = """
SELECT i.BillingCountry                     AS 国家,
       g.Name                               AS 流派,
       ROUND(SUM(il.UnitPrice * il.Quantity), 2) AS 收入
FROM Invoice i
JOIN InvoiceLine il ON il.InvoiceId = i.InvoiceId
JOIN Track  t ON t.TrackId  = il.TrackId
JOIN Genre  g ON g.GenreId  = t.GenreId
WHERE i.BillingCountry IN ('USA', 'Canada', 'France', 'Brazil', 'Germany')
GROUP BY i.BillingCountry, g.Name;
"""
mat = pd.read_sql_query(query, conn)
pivot = mat.pivot(index='流派', columns='国家', values='收入').fillna(0)
pivot = pivot.loc[pivot.sum(axis=1).nlargest(6).index,
                  ['USA', 'Canada', 'France', 'Brazil', 'Germany']].round(2)

plt.figure(figsize=(9.5, 5.6))
im = plt.imshow(pivot.values, cmap='YlOrRd', aspect='auto')
plt.xticks(range(len(pivot.columns)), pivot.columns, fontsize=11)
plt.yticks(range(len(pivot.index)), pivot.index, fontsize=11)
vmax = pivot.values.max()
import matplotlib.patheffects as pe
for i in range(len(pivot.index)):
    for j in range(len(pivot.columns)):
        v = pivot.values[i, j]
        if v > vmax * 0.66:                        # 深底用白字 + 描边，保证任何色阶都读得清
            plt.text(j, i, f'{v:.0f}', ha='center', va='center', fontsize=10,
                     color='white',
                     path_effects=[pe.withStroke(linewidth=0.9, foreground='#7a3300')])
        else:
            plt.text(j, i, f'{v:.0f}', ha='center', va='center', fontsize=10,
                     color='#333333')
plt.colorbar(im, label='收入（元）')
plt.title('国家 × 流派 收入热力图：最亮的那一格才是促销落点', fontsize=14, pad=12)
plt.tight_layout()
plt.show()

rock5 = pivot.loc['Rock'].sum()
print(f"最大的一格是 USA × Rock：155.43 元，比第二名 Canada × Rock（105.93 元）高 47%。")
print(f'USA 一国 523.06 元（占全站 22.46%），Rock 全站 826.65 元（占 35.5%），'
      f'五个头部国家里的 Rock 合计 {rock5:.2f} 元，占 Rock 全球收入的 {rock5 / 826.65 * 100:.1f}%。')
print('所以促销组合是「USA 市场 + Rock 流派」：既在最大的市场里，又落在该市场最能打的流派上。')
print('次选 Canada × Rock；Brazil × Latin 值得小规模试水（52.47 元，是 Latin 在五国里的最高格）。')'''))


# ---------------------------------------------------------------- 执行
def to_src(text):
    return text.splitlines(keepends=True)


class Runner:
    def __init__(self):
        self.km = KernelManager(kernel_name='portfolio-venv')
        self.km.start_kernel(cwd=NB_DIR)
        self.kc = self.km.client()
        self.kc.start_channels()
        self.kc.wait_for_ready(timeout=90)

    def run(self, code, timeout=180):
        mid = self.kc.execute(code, allow_stdin=False, store_history=True)
        outs, count = [], None
        while True:
            msg = self.kc.get_iopub_msg(timeout=timeout)
            if msg['parent_header'].get('msg_id') != mid:
                continue
            t, c = msg['msg_type'], msg['content']
            if t == 'status' and c.get('execution_state') == 'idle':
                break
            if t == 'stream':
                outs.append({'output_type': 'stream', 'name': c['name'], 'text': c['text']})
            elif t in ('display_data', 'execute_result'):
                o = {'output_type': t, 'data': c.get('data', {}),
                     'metadata': c.get('metadata', {})}
                if t == 'execute_result':
                    o['execution_count'] = c.get('execution_count')
                outs.append(o)
            elif t == 'error':
                outs.append({'output_type': 'error', 'ename': c['ename'],
                             'evalue': c['evalue'], 'traceback': c['traceback']})
        reply = self.kc.get_shell_msg(timeout=timeout)
        count = reply['content'].get('execution_count')
        return outs, count

    def close(self):
        try:
            self.kc.stop_channels()
            self.km.shutdown_kernel(now=True)
        except Exception:
            pass


def main():
    src_nb = NB_SRC if os.path.exists(NB_SRC) else NB
    if not os.path.exists(src_nb):
        sys.exit('notebook 不存在: ' + src_nb)
    if not os.path.exists(NB_SRC):
        shutil.copy(NB, NB_SRC)

    nb = json.load(open(src_nb, encoding='utf-8'))
    cells = nb['cells']
    # 丢掉尾部占位的「其余问题」与空 markdown
    keep = [c for c in cells
            if not (c['cell_type'] == 'markdown'
                    and ''.join(c['source']).strip().startswith('## 其余问题'))]
    while keep and keep[-1]['cell_type'] == 'markdown' and not ''.join(keep[-1]['source']).strip():
        keep.pop()

    # 修复原 cell 1 的字体设置：单字体 SimHei 缺 ô 等拉丁扩展字符，改成 fallback 列表
    for c in keep:
        if c['cell_type'] != 'code':
            continue
        s = ''.join(c['source'])
        if "rcParams['font.family']='SimHei'" in s:
            s = s.replace("rcParams['font.family']='SimHei'", FONT_BLOCK.rstrip('\n'))
        elif "rcParams['font.family'] = 'SimHei'" in s:
            s = s.replace("rcParams['font.family'] = 'SimHei'", FONT_BLOCK.rstrip('\n'))
        c['source'] = to_src(s)
    print('保留原 cell:', len(keep))

    r = Runner()
    try:
        r.run(SETUP)
        seq = 5
        for kind, src in CELLS:
            if kind == 'md':
                keep.append({'cell_type': 'markdown', 'metadata': {}, 'source': to_src(src)})
                continue
            outs, count = r.run(src)
            bad = [o for o in outs if o.get('output_type') == 'error']
            tag = 'ERR' if bad else 'ok'
            print(f'[{tag}] cell#{seq} {src.strip().splitlines()[0][:60]}')
            if bad:
                for b in bad:
                    print('   ', b['ename'], b['evalue'])
            keep.append({'cell_type': 'code', 'execution_count': count or seq,
                         'metadata': {}, 'outputs': outs, 'source': to_src(src)})
            seq += 1
    finally:
        r.close()

    # 统一重编号（旧 cell 停在 4，新 cell 在新内核里从 1 计起，这里拉平成 1..N）
    n = 0
    for c in keep:
        if c['cell_type'] != 'code':
            continue
        n += 1
        c['execution_count'] = n
        for o in c.get('outputs', []):
            if o.get('output_type') == 'execute_result':
                o['execution_count'] = n

    nb['cells'] = keep
    nb['nbformat'] = 4
    nb['nbformat_minor'] = 5
    json.dump(nb, open(NB, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('written', NB, os.path.getsize(NB), 'bytes')


if __name__ == '__main__':
    main()
