-- Chinook 音乐商店 · 10 个业务问题
-- 用法：在 VS Code 的 SQLite 扩展里打开 ../data/chinook.db，逐条写、逐条跑。
-- 提示：先写子查询跑通，再考虑优化；每条 SQL 末尾记得加 ;

-- Q1. 收入最高的 5 个国家是哪些？集中度如何？
-- 提示：Invoice.Total 求和，按 BillingCountry 分组
select BillingCountry,sum(Total),round(sum(Total)*100.0/(select sum(Total) from Invoice),2)as 占比
from Invoice
group by BillingCountry
order by sum(Total) desc
limit 5;
#结论 ： 收入最高的 5 个国家是美国、加拿大、巴西、德国和法国。美国占据了最大的收入份额为523.06占比为22.46，其次是加拿大303.96占比为13.05，法国195.1占比为8.38，巴西190.1占比为8.16，德国156.48占比为6.72
-- Q2. 各流派的销量和销售额排名，销量第一和收入第一是同一个吗？
-- 提示：InvoiceLine → Track → Genre
select Track.GenreId,Genre.Name,sum(InvoiceLine.Quantity) as 销量,round(sum(InvoiceLine.UnitPrice*InvoiceLine.Quantity),2) as 收入
from InvoiceLine,Track,Genre
where Genre.GenreId=Track.GenreId and Track.TrackId=InvoiceLine.TrackId
group by Track.GenreId,Genre.Name
order by 销量 DESC,收入 DESC;
#结论：销量第一是Rock为835，收入第一为Rock826.65 所以是同一个
-- Q3. 头部客户贡献了多少收入？符合二八法则吗？
-- 提示：按 CustomerId 汇总，用窗口函数算累计占比
with hz as (select CustomerId,sum(total) 客户收入 from invoice group by CustomerId)
,pmhj as(select CustomerId,客户收入, row_number() OVER(order by 客户收入 desc) as 排名,
sum(客户收入) over(order by 客户收入 desc rows between UNBOUNDED PRECEDING and CURRENT row) as 累计收入 from hz)
select 排名,CustomerId,round(客户收入,2) 客户收入,round(累计收入,2) 累计收入,round(累计收入/(select sum(total) from Invoice ),2) as 占比
from pmhj order by 排名 ;
#结论:不符合二八法则，一共59名客户，取前百分之20约为12人，前12人共占比百分之23远远低于百分之80
-- Q4. 月度收入趋势，有没有季节波动？
-- 提示：strftime('%Y-%m', InvoiceDate)
select
        case
        when strftime('%m', Invoice.InvoiceDate) in ('03','04','05') then '春季'
        when strftime('%m', Invoice.InvoiceDate) in ('06','07','08') then '夏季'
        when strftime('%m', Invoice.InvoiceDate) in ('09','10','11') then '秋季'
        when strftime('%m', Invoice.InvoiceDate) in ('12','01','02') then '冬季'
        end  as season
 ,round(sum(Invoice.total),2) as 季收入 from Invoice  group by season;
select strftime('%Y-%m', Invoice.InvoiceDate) as 月份,count(*) as 订单数,round(sum(Invoice.total),2) as 月收入 from Invoice group by 月份 order by 月份;
 #结论：2021年到2025年共60个月，受季节影响较小其中 43 个月数值完全一致，最长连续 11 个月无任何变化
-- Q5. 每个员工的客户销售额排名
-- 提示：Customer.SupportRepId → Employee.EmployeeId
WITH A AS (select Employeeid,round(sum(invoice.total),2) as 金额 from Customer,Invoice,Employee where Customer.SupportRepId=Employee.EmployeeId and Invoice.CustomerId=Customer.CustomerId
group by Employee.EmployeeId)
SELECT EmployeeId,金额,rank() over(order by 金额 desc)as 排名 from A order by 排名;
#结论：3号员工的销售额为833.04最高，排名第一 ，4号员工的销售额为775.4，排名第二，5号员工的销售额为720.16，排名第三
-- Q6. 客单价最高的国家 vs 订单数最多的国家
-- 提示：AVG(Total) 和 COUNT(*)
select BillingCountry,count(*) 订单数,avg(total) 客单价 from invoice group by BillingCountry order by 客单价 desc  limit 1;
select count(*) 订单数,BillingCountry,round(avg(total),2) 客单价 from Invoice group by BillingCountry order by 订单数 desc limit 1;
#结论：客单价最高的国家是chile客单价为6.66,订单数为7，而订单数最多的国家为usa客单价为5.75,订单数为91
#这说明：客单价最高不一定赚的最多，而客单价哪怕不是最高，若是订单数多，也可以赚的很多
-- Q7. 只买过一次的客户占比
-- 提示：先按 CustomerId 数订单，再统计 =1 的比例
select CustomerId,count(InvoiceId) 数量 from invoice GROUP BY CustomerId HAVING 数量=1;
select count(*) 总订单 from Invoice  ;
#结论：只买一次的客户为0，占比为0%，说明商品的回头客很多
-- Q8. 最畅销的 10 首歌分别属于哪些艺人？
-- 提示：InvoiceLine → Track → Album → Artist
SELECT t.Name AS 歌名, ar.Name AS 艺人, SUM(il.Quantity) AS 销量
FROM InvoiceLine il
JOIN Track t   ON t.TrackId = il.TrackId
JOIN Album al  ON al.AlbumId = t.AlbumId
JOIN Artist ar ON ar.ArtistId = al.ArtistId
GROUP BY t.TrackId
ORDER BY 销量 DESC, t.TrackId
LIMIT 10;

#结论：最畅销的 10 首单曲销量全部为 2 次，全库并列 2 次的歌曲多达 256 首
-- Q9. 各媒体类型的使用占比
-- 提示：InvoiceLine → Track → MediaType
select MediaType.name,round(sum(InvoiceLine.quantity)*100.0/(
select sum(InvoiceLine.quantity) from MediaType,Track,InvoiceLine
where MediaType.MediaTypeId=Track.MediaTypeId and Track.TrackId=InvoiceLine.TrackId
),2) as 比例 from MediaType,Track,InvoiceLine
where MediaType.MediaTypeId=Track.MediaTypeId and Track.TrackId=InvoiceLine.TrackId
group by MediaType.name order by 比例 desc;
#MPEG 音频绝对主导，销量占比 88.21%；加上 Protected AAC 的 6.52%，这两种格式合计吃掉 94.73% 的销量。​ 剩下三种格式加起来不到 5%。
-- Q10. 如果做促销，优先推哪个流派、哪个国家？
-- 提示：结合 Q1 和 Q2 的结论，用数据支撑你的选择
#优先推荐美国和Rock流派，因为美国是收入最高的国家收入份额为523.06占比为22.46，而Rock是销量和收入都排名第一的流派销量第一是Rock为835，收入第一为Rock826.65 。
