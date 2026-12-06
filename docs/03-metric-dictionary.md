# 指标口径字典

## 1. 口径原则

- 金额统一使用 `DECIMAL`，单位为元。
- 时间口径默认按业务发生日期 `dt` 分区。
- 有效订单状态：`COMPLETED`、`SHIPPED`、`PAID`。
- 退款口径：`refund_status = 'SUCCESS'`。
- 所有核心指标必须在 DWS 或 ADS 层统一计算，避免各报表自行解释。

## 2. 交易指标

| 指标 | 英文 | 口径 | 计算方式 |
|---|---|---|---|
| GMV | Gross Merchandise Value | 有效订单的商品原价总额 | `sum(unit_price * quantity)` |
| 实付金额 | Pay Amount | 有效订单明细实付总额 | `sum(item_pay_amount)` |
| 退款金额 | Refund Amount | 成功退款金额 | `sum(refund_amount)` |
| 订单数 | Order Count | 有效订单去重数 | `count(distinct order_id)` |
| 支付订单数 | Paid Order Count | 实付大于 0 的订单去重数 | `count(distinct case when item_pay_amount > 0 then order_id end)` |
| 成交买家数 | Buyer Count | 有效订单用户去重数 | `count(distinct user_sk)` |
| 商品件数 | Item Count | 有效订单商品数量合计 | `sum(quantity)` |
| 客单价 | AOV | 实付金额 / 支付订单数 | `pay_amount / paid_order_count` |
| 退款率 | Refund Rate | 退款金额 / 实付金额 | `refund_amount / pay_amount` |
| 支付转化率 | Pay Conversion Rate | 支付订单数 / 订单数 | `paid_order_count / order_count` |

## 3. 用户行为指标

| 指标 | 英文 | 口径 |
|---|---|---|
| 浏览量 | View Count | `event_type = 'view'` 的事件数 |
| 加购数 | Cart Count | `event_type = 'cart'` 的事件数 |
| 下单事件数 | Order Event Count | `event_type = 'order'` 的事件数 |
| 支付事件数 | Pay Event Count | `event_type = 'pay'` 的事件数 |
| 行为转化率 | Behavior Conversion Rate | 支付事件数 / 浏览量 |

## 4. 用户价值指标

### RFM

- R：最近一次有效订单距离统计日的天数，越小越好。
- F：最近 90 天有效订单数，越大越好。
- M：最近 90 天实付金额，越大越好。

评分方式：

- 各维度按 `ntile(5)` 分为 5 档。
- R 按最近订单时间升序评分，越近分数越高。
- F、M 按数值升序评分，越大分数越高。
- `rfm_score = r_score || f_score || m_score`。

分层规则：

- 重要价值用户：R、F、M 均高。
- 重要发展用户：R 高、F 低。
- 重要保持用户：R 低、F 高。
- 重要挽留用户：R、F 均低。
- 其他：一般用户。

## 5. 示例 SQL

```sql
SELECT
    dt,
    SUM(unit_price * quantity) AS gmv,
    SUM(item_pay_amount) AS pay_amount,
    COUNT(DISTINCT order_id) AS order_count,
    COUNT(DISTINCT user_sk) AS buyer_count
FROM fact_order_item
WHERE order_status IN ('COMPLETED', 'SHIPPED', 'PAID')
GROUP BY dt;
```

## 6. 口径落地要点

- GMV 与实付不是同一个指标，GMV 使用商品原价，实付使用优惠后金额。
- 订单数按订单去重，商品件数按数量求和，二者不能混用。
- 退款按退款发生日期统计，与订单日期可能不同。
- 转化率必须明确分子分母，是“订单到支付”还是“行为到支付”。
- RFM 的统计窗口和分档方法需要固定，否则用户标签不可比。
