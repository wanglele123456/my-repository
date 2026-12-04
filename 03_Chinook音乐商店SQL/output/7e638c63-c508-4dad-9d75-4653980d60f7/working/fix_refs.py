# -*- coding: utf-8 -*-
"""修正重编号后的交叉引用，并补齐 9.4 缺失正文。"""
import io

HTML = r"D:/AI生成/数据分析作品集/03_Chinook音乐商店SQL/output/7e638c63-c508-4dad-9d75-4653980d60f7/stage2/formatted-窗口函数.html"
s = io.open(HTML, encoding="utf-8").read()
n0 = len(s)
log = []

fixes = [
    # 综合实战由第七章变为第八章
    ("（见第七节）", "（见第八节）"),
    # LAST_VALUE 陷阱由 5.2 变为 6.2
    ("见 5.2 节", "见 6.2 节"),
]
for a, b in fixes:
    c = s.count(a)
    s = s.replace(a, b)
    log.append("%s -> %s : %d 处" % (a, b, c))

# 9.4 补正文（原本紧跟 9.5，缺正文）
anchor = "<h3>9.4 混淆 ROW_NUMBER / RANK / DENSE_RANK</h3>"
body = """<p class="para">三者在没有并列时结果完全一样，一旦出现并列就立刻分化：ROW_NUMBER 强行排出 1、2、3；RANK 给并列同名次但会跳号（1、1、3）；DENSE_RANK 给并列同名次且不跳号（1、1、2）。选错的典型症状是“排名里莫名出现跳号”，或者“取前 N 名时人数多出来”。</p>
"""
if anchor in s and "<h3>9.5" in s:
    s = s.replace(anchor, anchor + body, 1)
    log.append("9.4 已补正文")

io.open(HTML, "w", encoding="utf-8").write(s)
print("\n".join(log))
print("size: %d -> %d" % (n0, len(s)))
