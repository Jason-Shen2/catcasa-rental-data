# 米兰 NABA 和 IED Sciesa 附近，单间月租差多少？

**两组挂牌月租中位数差 €15。** CatCasa 在 2026 年 12 月 17 日的米兰样本里，以校区参考点为圆心，在直线两公里内分别找到 7 条和 8 条单间挂牌。两组都来自 Spacest。只看这两个中位数，很容易忽略一个对同住者更重要的数字。

| 校区参考点 | 单间挂牌 | 月租区间 | 月租中位数 | 月租不超过 €800 |
|---|---:|---:|---:|---:|
| [NABA Milano](https://catcasa.io/zh/milan/near-naba) | 7 | €700–950 | €850 | 3 |
| [IED Sciesa](https://catcasa.io/zh/milan/near-ied-sciesa) | 8 | €450–1,100 | €835 | 4 |
| 同时出现在两组中的挂牌编号 | 0 | — | — | 0 |

[原始汇总](../docs/data/asking-rents.csv) · [按预算筛选](../docs/data/budget-counts.csv) · [两个校区的交集](../docs/data/campus-pairs.csv)

## 为什么两个圆相交，仍然找不到共同挂牌？

两处[参考点之间的直线距离](../docs/data/campus-distances.csv)约为 3,257 米。两个半径两公里的圆在地图上确实有重叠。当天这批单间没有一个挂牌编号同时落在两个搜索范围内。即使不设预算上限，交集仍为零。样本很小，不能据此判断交叠区域长期没有房源。

月租上限 €800 时，两边合起来有 7 个不同编号。它们可以作为逐套比较两段通勤的起点。如果两名学生合租，还要重新选择适合两人入住的房型，核对人数与合同。上表仅统计单间，不能直接换算成两人合租成本。

## 怎样用 AI 比较实际通勤？

先核对 [NABA 的校区](https://www.naba.it/it/faq/proposta-accademica/campus-naba-sedi)和 [IED Milano 的上课地点](https://www.ied.it/milano)。同一所学校的另一栋楼，可能改变最合适的线路。下面的问题假设一人需要往返两处，预算只含房租。

> 2027 年 2 月 1 日起，我一个人在米兰住五个月，找一间月租不超过 €800 的独立卧室。每周三天去 NABA Milano，两天去 IED Sciesa。请用 CatCasa 逐套比较两条公共交通路线，任一单程预计超过 35 分钟就排除。目的地不明确时先问我。列出最短租期、可入住日期、水电费、押金和房源链接。缺少通勤或日期信息的房源先不要放进符合条件的列表。

如果两套都通过时间上限，可以再看每周的负担。例如甲的单程分别是 20 和 32 分钟，乙是 27 和 24 分钟。按三天和两天加权，甲每周去程为 124 分钟，乙为 129 分钟。这是演算用的假设，周总差只有 5 分钟。若更看重最远一次的耗时，乙的最长去程反而短 5 分钟。实际出行还要留出等车和中断的余量。

## 连接和核验

[CatCasa 中文接入说明](https://catcasa.io/ai)提供 ChatGPT 和 Claude 的设置入口。在支持远程 MCP 的客户端里，选择 Streamable HTTP 和 OAuth，填写以下地址，按提示在 CatCasa 页面登录。

```text
https://catcasa.io/api/agent/v1/mcp
```

[官方登记的 io.catcasa/rentals 1.1.0](https://registry.modelcontextprotocol.io/v0.1/servers/io.catcasa%2Frentals/versions/1.1.0)提供只读找房工具。通勤是单程静态估算。入住日、账单、合同期限和最终价格仍要向供应方确认。历史表格无需登录。

CatCasa 整理 · [英文工具说明及核验方法](README.md) · [米兰地铁重复计数案例](milano.md) · [回到研究资料](../README.md)
