const $ = (selector) => document.querySelector(selector);

const currencyFormatter = new Intl.NumberFormat("zh-CN", {
  style: "currency",
  currency: "CNY",
  maximumFractionDigits: 0,
});

const numberFormatter = new Intl.NumberFormat("zh-CN");

function formatCurrency(value) {
  return currencyFormatter.format(value || 0);
}

function formatCompactCurrency(value) {
  const amount = Number(value || 0);
  if (Math.abs(amount) >= 100000000) return `¥${(amount / 100000000).toFixed(2)}亿`;
  if (Math.abs(amount) >= 10000) return `¥${(amount / 10000).toFixed(1)}万`;
  if (Math.abs(amount) >= 1000) return `¥${(amount / 1000).toFixed(1)}k`;
  return `¥${amount.toFixed(0)}`;
}

function formatNumber(value) {
  return numberFormatter.format(value || 0);
}

function formatPercent(value, digits = 1) {
  return `${(Number(value || 0) * 100).toFixed(digits)}%`;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderMeta(data) {
  const { meta } = data;
  $("#date-range").textContent = `${meta.date_range[0]} — ${meta.date_range[1]}`;
  $("#data-scale").innerHTML = [
    ["订单", meta.row_counts.orders],
    ["订单明细", meta.row_counts.order_items],
    ["用户", meta.row_counts.users],
    ["行为事件", meta.row_counts.events],
  ].map(([label, value]) => `
    <div class="hero-stat">
      <span>${escapeHtml(label)}</span>
      <strong>${formatNumber(value)}</strong>
    </div>
  `).join("");

  const passed = meta.quality.status === "PASS";
  $("#quality-badge").textContent = passed ? "DQ PASS" : "DQ FAIL";
  $("#quality-badge").classList.toggle("badge-success", passed);
  $("#quality-text").textContent = passed
    ? `数据质量校验通过 · ${meta.quality.error_count} 个错误`
    : `数据质量校验失败 · ${meta.quality.error_count} 个错误`;
}

function renderKpis(data) {
  const { kpis } = data;
  const cards = [
    { label: "GMV", value: formatCurrency(kpis.gmv), note: "有效订单商品原价总额", color: "var(--cyan)" },
    { label: "实付金额", value: formatCurrency(kpis.pay_amount), note: "优惠后订单明细实付", color: "var(--blue)" },
    { label: "订单数", value: formatNumber(kpis.order_count), note: `${formatNumber(kpis.paid_order_count)} 笔支付订单`, color: "var(--purple)" },
    { label: "成交买家", value: formatNumber(kpis.buyer_count), note: `${formatNumber(kpis.item_count)} 件商品`, color: "var(--green)" },
    { label: "客单价", value: formatCurrency(kpis.aov), note: "实付金额 / 支付订单数", color: "var(--amber)" },
    { label: "退款率", value: formatPercent(kpis.refund_rate, 2), note: `退款 ${formatCompactCurrency(kpis.refund_amount)}`, color: "var(--red)" },
  ];

  $("#kpis").innerHTML = cards.map((card) => `
    <article class="kpi-card" style="--accent:${card.color}">
      <div class="kpi-label">
        <span>${escapeHtml(card.label)}</span>
        <i></i>
      </div>
      <div class="kpi-value">${escapeHtml(card.value)}</div>
      <div class="kpi-note">${escapeHtml(card.note)}</div>
    </article>
  `).join("");
}

function renderSalesChart(daily) {
  const container = $("#sales-chart");
  const width = Math.max(container.clientWidth || 860, 720);
  const height = 310;
  const padding = { top: 22, right: 26, bottom: 44, left: 66 };
  const innerWidth = width - padding.left - padding.right;
  const innerHeight = height - padding.top - padding.bottom;
  const maxValue = Math.max(...daily.flatMap((row) => [row.gmv, row.pay_amount, row.refund_amount]), 1) * 1.16;
  const x = (index) => padding.left + (innerWidth * index) / Math.max(daily.length - 1, 1);
  const y = (value) => padding.top + innerHeight - (Number(value || 0) / maxValue) * innerHeight;
  const pathFor = (key) => daily.map((row, index) => `${index === 0 ? "M" : "L"} ${x(index)} ${y(row[key])}`).join(" ");
  const gmvPath = pathFor("gmv");
  const payPath = pathFor("pay_amount");
  const refundPath = pathFor("refund_amount");
  const areaPath = `${gmvPath} L ${x(daily.length - 1)} ${y(0)} L ${x(0)} ${y(0)} Z`;
  const gridValues = [0, 0.25, 0.5, 0.75, 1];

  const grid = gridValues.map((ratio) => {
    const value = maxValue * ratio;
    const gridY = y(value);
    return `
      <line x1="${padding.left}" y1="${gridY}" x2="${width - padding.right}" y2="${gridY}"></line>
      <text x="${padding.left - 12}" y="${gridY + 3}" text-anchor="end">${escapeHtml(formatCompactCurrency(value))}</text>
    `;
  }).join("");

  const labels = daily.map((row, index) => `
    <text x="${x(index)}" y="${height - 16}" text-anchor="middle">${escapeHtml(row.date.slice(5))}</text>
  `).join("");

  const points = daily.map((row, index) => `
    <circle cx="${x(index)}" cy="${y(row.gmv)}" r="3.5" fill="#39d0d8" stroke="#07111f" stroke-width="2"></circle>
    <circle cx="${x(index)}" cy="${y(row.pay_amount)}" r="3.5" fill="#5b8ff9" stroke="#07111f" stroke-width="2"></circle>
    <circle cx="${x(index)}" cy="${y(row.refund_amount)}" r="3" fill="#fb7185" stroke="#07111f" stroke-width="2"></circle>
  `).join("");

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="GMV、实付与退款趋势图">
      <defs>
        <linearGradient id="gmv-area" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#39d0d8" stop-opacity="0.24"></stop>
          <stop offset="100%" stop-color="#39d0d8" stop-opacity="0"></stop>
        </linearGradient>
      </defs>
      <g class="chart-grid">${grid}</g>
      <path d="${areaPath}" fill="url(#gmv-area)"></path>
      <path d="${gmvPath}" fill="none" stroke="#39d0d8" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"></path>
      <path d="${payPath}" fill="none" stroke="#5b8ff9" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"></path>
      <path d="${refundPath}" fill="none" stroke="#fb7185" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"></path>
      ${points}
      <g class="chart-axis">${labels}</g>
    </svg>
  `;
}

function renderCategories(categories) {
  const maxValue = Math.max(...categories.map((row) => row.pay_amount), 1);
  $("#category-chart").innerHTML = categories.map((row) => `
    <div class="bar-row">
      <div class="bar-label" title="${escapeHtml(row.category_name)}">${escapeHtml(row.category_name)}</div>
      <div class="bar-track">
        <div class="bar-fill" style="width:${(row.pay_amount / maxValue) * 100}%"></div>
      </div>
      <div class="bar-value">${escapeHtml(formatCompactCurrency(row.pay_amount))} · ${formatPercent(row.ratio)}</div>
    </div>
  `).join("");
}

function renderTopProducts(products) {
  $("#top-products").innerHTML = products.map((row) => `
    <tr>
      <td>
        <span class="product-name" title="${escapeHtml(row.product_name)}">${escapeHtml(row.product_name)}</span>
        <span class="product-id">${escapeHtml(row.product_id)}</span>
      </td>
      <td>${escapeHtml(row.category_name)}</td>
      <td class="numeric">${formatNumber(row.sale_quantity)}</td>
      <td class="numeric">${escapeHtml(formatCompactCurrency(row.pay_amount))}</td>
    </tr>
  `).join("");
}

function renderSegments(segments) {
  const colors = ["#39d0d8", "#5b8ff9", "#a78bfa", "#fbbf24", "#7189a5"];
  $("#segment-chart").innerHTML = segments.map((row, index) => `
    <article class="segment-card" style="--segment-color:${colors[index % colors.length]}">
      <strong>${formatNumber(row.count)}</strong>
      <span>${escapeHtml(row.segment)} · ${formatPercent(row.ratio)}</span>
      <div class="segment-bar"><i style="width:${row.ratio * 100}%"></i></div>
    </article>
  `).join("");
}

function renderFunnel(summary) {
  const rows = [
    ["浏览", summary.view],
    ["加购", summary.cart],
    ["下单", summary.order],
    ["支付", summary.pay],
  ];
  const maxValue = Math.max(...rows.map(([, value]) => value), 1);
  $("#funnel-chart").innerHTML = rows.map(([label, value]) => `
    <div class="funnel-row">
      <div class="funnel-label">${escapeHtml(label)}</div>
      <div class="funnel-track">
        <div class="funnel-fill" style="width:${Math.max((value / maxValue) * 100, 8)}%">${formatNumber(value)}</div>
      </div>
      <div class="funnel-rate">${formatPercent(value / maxValue)}</div>
    </div>
  `).join("");
}

async function init() {
  try {
    const response = await fetch("data.json", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    renderMeta(data);
    renderKpis(data);
    renderSalesChart(data.daily);
    renderCategories(data.categories);
    renderTopProducts(data.top_products);
    renderSegments(data.user_segments);
    renderFunnel(data.events.summary);
  } catch (error) {
    console.error(error);
    ["#kpis", "#sales-chart", "#category-chart", "#top-products", "#segment-chart", "#funnel-chart"].forEach((selector) => {
      const target = $(selector);
      if (target) target.innerHTML = `<div class="error-box">数据加载失败：${escapeHtml(error.message)}。请通过本地 HTTP 服务打开页面。</div>`;
    });
  }
}

init();
