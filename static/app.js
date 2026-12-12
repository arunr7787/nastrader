// shared helpers, tabs, price chart, news and the bot replay
const $ = id => document.getElementById(id);
const money = n => n.toLocaleString("en-US", {style: "currency", currency: "USD"});
const signed = n => (n > 0 ? "+" : "") + money(n);
const cls = n => (n > 0 ? "pos" : n < 0 ? "neg" : "");
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

document.querySelectorAll("#tabs button").forEach(tab => {
  tab.onclick = () => {
    document.querySelectorAll("#tabs button").forEach(b => b.classList.toggle("on", b === tab));
    document.querySelectorAll(".view").forEach(v => { v.hidden = v.id !== "view-" + tab.dataset.view; });
    document.body.classList.toggle("trading", tab.dataset.view === "trade");
    window.scrollTo(0, 0);
    if (tab.dataset.view === "bot") loadAI();
  };
});
document.body.classList.add("trading");

const shortDate = d => new Date(d + "T00:00").toLocaleDateString("en-US", {month: "short", day: "numeric"});

async function loadPrices() {
  const msg = $("chartmsg");
  try {
    const data = await (await fetch("/api/prices")).json();
    if (!data.rows.length) { msg.textContent = "No price data."; return; }
    $("chartbox").style.display = "block";
    msg.style.display = "none";
    $("pricemeta").textContent = "daily · " + (data.source === "sample" ? "sample data" : "live");
    new Chart($("pricechart"), {
      type: "line",
      data: {
        labels: data.rows.map(r => r.date),
        datasets: [{ data: data.rows.map(r => r.close), borderColor: "#d4d0ff", borderWidth: 1.5, pointRadius: 0, tension: 0.2 }],
      },
      options: {
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: "#8b8b93", maxTicksLimit: 5, maxRotation: 0, callback(i) { return shortDate(this.getLabelForValue(i)); } }, grid: { color: "#222226" } },
          y: { ticks: { color: "#8b8b93", callback: v => "$" + v }, grid: { color: "#222226" } },
        },
      },
    });
  } catch (e) {
    msg.textContent = "Could not load prices.";
  }
}

async function loadNews() {
  const box = $("newslist");
  try {
    const items = (await (await fetch("/api/news")).json()).items;
    if (!items.length) { box.innerHTML = '<p class="empty">No headlines right now.</p>'; return; }
    box.innerHTML = items.map(i => {
      const when = i.time ? new Date(i.time * 1000).toLocaleString([], {month: "short", day: "numeric", hour: "2-digit", minute: "2-digit"}) : "";
      const link = /^https?:/.test(i.link) ? i.link : "#";
      return `<div class="item"><a href="${esc(link)}" target="_blank" rel="noopener">${esc(i.title)}</a>` +
        `<div class="meta"><span class="tag ${i.tag}">${i.tag}</span> ${esc(i.source)} · ${when}</div></div>`;
    }).join("");
  } catch (e) {
    box.innerHTML = '<p class="empty">Could not load headlines.</p>';
  }
}

function showBot(d) {
  const p = d.position;
  const change = d.equity - d.start_cash;
  $("positionbox").innerHTML = '<dl class="stats">' +
    (p ? `<dt>Holding</dt><dd>${p.shares} QQQ @ ${money(p.entry)}</dd><dt>Stop</dt><dd>${money(p.stop)}</dd>`
       : '<dt>Holding</dt><dd>No open position</dd>') +
    `<dt>Last price</dt><dd>${money(d.last_price)}</dd><dt>Cash</dt><dd>${money(d.cash)}</dd>` +
    `<dt>Equity</dt><dd>${money(d.equity)} <span class="${cls(change)}">(${signed(change)})</span></dd></dl>`;

  const trades = d.trades.slice().reverse();
  $("tradesbox").innerHTML = trades.length
    ? "<table><tr><th>Date</th><th>Side</th><th>Qty</th><th>Price</th><th>P/L</th></tr>" +
      trades.map(t => `<tr><td>${t.date}</td><td>${t.side}</td><td>${t.shares}</td><td>${money(t.price)}</td>` +
        `<td class="${cls(t.pnl)}">${t.side === "sell" ? money(t.pnl) : ""}</td></tr>`).join("") + "</table>"
    : '<p class="empty">No trades yet.</p>';

  const log = d.log.slice().reverse();
  $("logbox").innerHTML = log.length
    ? log.map(e => `<div class="logline"><span class="meta"><span class="tag ${e.action === "buy" ? "positive" : e.action === "sell" ? "negative" : "neutral"}">${e.action}</span> ${e.date}</span>${esc(e.reason)}</div>`).join("")
    : '<p class="empty">No decisions yet.</p>';
}

async function loadTrading() {
  try {
    showBot(await (await fetch("/api/trading")).json());
  } catch (e) {
    for (const id of ["positionbox", "tradesbox", "logbox"])
      $(id).innerHTML = '<p class="empty">Could not load trading data.</p>';
  }
}

// stays hidden unless the server has a key for it
async function loadAI() {
  try {
    const d = await (await fetch("/api/ai")).json();
    if (!d.enabled) return;
    $("ai").hidden = false;
    const tag = {buy: "positive", sell: "negative", hold: "neutral"}[d.decision];
    $("aibox").innerHTML = d.error
      ? `<p class="empty">${esc(d.error)}</p>`
      : `<div class="logline"><span class="tag ${tag}">${d.decision}</span> ${esc(d.reason)}</div>`;
  } catch (e) {
    $("ai").hidden = true;
  }
}

loadPrices();
loadNews();
loadTrading();
setInterval(loadNews, 300000);
