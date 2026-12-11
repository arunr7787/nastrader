// your own paper account: one big button, Buy when flat and Sell when holding
let account = null;
let amount = Number(localStorage.getItem("amount")) || 10000;
let busy = false;

function toast(text, bad) {
  const t = $("toast");
  t.textContent = text;
  t.className = bad ? "bad" : "";
  t.hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => { t.hidden = true; }, 4000);
}

function showAccount(d) {
  account = d;
  const q = d.quote, p = d.position;
  const change = q.price - q.prev_close;
  $("price").textContent = money(q.price);
  $("daychange").textContent = `${signed(change)} (${(change / q.prev_close * 100).toFixed(2)}%)`;
  $("daychange").className = cls(change);
  const old = Date.now() / 1000 - q.time > 900;
  const asOf = new Date(q.time * 1000).toLocaleString([], {weekday: "short", hour: "2-digit", minute: "2-digit"});
  $("market").textContent = q.source === "sample" ? "sample data" : old ? `market closed · last ${asOf}` : `live · ${asOf}`;
  $("equity").textContent = money(d.equity);
  $("cash").textContent = money(d.cash);
  $("totalpnl").textContent = signed(d.total_pnl);
  $("totalpnl").className = cls(d.total_pnl);

  $("mybox").innerHTML = p
    ? '<dl class="stats">' +
      `<dt>Holding</dt><dd>${p.shares} QQQ · ${money(p.value)}</dd><dt>Bought at</dt><dd>${money(p.entry)}</dd>` +
      `<dt>Stop-loss</dt><dd>${money(p.stop)}</dd><dt>Open P/L</dt><dd class="${cls(p.pnl)}">${signed(p.pnl)}</dd></dl>`
    : '<p class="empty">No position. Pick an amount and tap Buy. A 2% stop-loss is set for you.</p>';

  const closedNote = !p && !d.blocked && old ? "Market closed: orders fill at the last price." : "";
  const note = p && q.source === "sample" ? "Live price unavailable. Orders are paused." : (!p && d.blocked) || closedNote;
  $("notice").textContent = note;
  $("notice").hidden = !note;

  const trades = d.trades.slice().reverse();
  $("mytradesbox").innerHTML = trades.length
    ? trades.map(t => `<div class="row"><div><span class="tag ${t.side === "buy" ? "positive" : "negative"}">${t.side}</span> ${t.shares} QQQ` +
        `<div class="meta">${t.date} ${t.time || ""} · ${esc(t.reason)}</div></div>` +
        `<div class="num">${money(t.price)}<div class="${cls(t.pnl)}">${t.side === "sell" ? signed(t.pnl) : ""}</div></div></div>`).join("")
    : '<p class="empty">No trades yet.</p>';
  showButton();
}

function showButton() {
  const button = $("action");
  const p = account && account.position;
  $("amounts").hidden = Boolean(p);
  document.querySelectorAll("#amounts button").forEach(b => b.classList.toggle("on", Number(b.dataset.amount) === amount));
  if (!account) return;
  const shares = Math.floor(amount / account.quote.price);
  button.textContent = p ? `Sell all ${p.shares} QQQ` : `Buy ${shares} QQQ`;
  button.className = "big " + (p ? "sell" : "buy");
  button.disabled = busy || (p ? account.quote.source === "sample" : Boolean(account.blocked));
}

async function loadAccount() {
  if (busy) return;
  try {
    const res = await fetch("/api/account");
    if (!res.ok) throw new Error();
    const data = await res.json();
    if (!busy) showAccount(data);
  } catch (e) {
    $("market").textContent = "offline, retrying";
    $("action").disabled = true;
  }
}

async function send(path, body, done) {
  busy = true;
  showButton();
  try {
    const res = await fetch(path, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
    const data = await res.json();
    busy = false;
    if (!res.ok) { toast(data.error, true); return loadAccount(); }
    showAccount(data);
    toast(done(data));
  } catch (e) {
    busy = false;
    toast("No reply. Check your trades before trying again.", true);
    loadAccount();
  }
}

document.querySelectorAll("#amounts button").forEach(b => {
  b.onclick = () => { amount = Number(b.dataset.amount); localStorage.setItem("amount", amount); showButton(); };
});

$("action").onclick = () => {
  const filled = d => `${d.filled.side === "buy" ? "Bought" : "Sold"} ${d.filled.shares} QQQ at ${money(d.filled.price)}` +
    (d.filled.side === "sell" ? ` · P/L ${signed(d.filled.pnl)}` : "");
  if (account.position) send("/api/sell", {}, filled);
  else send("/api/buy", {amount}, filled);
};

$("reset").onclick = () => {
  if (confirm("Reset your paper account? This clears your trades.")) send("/api/reset", {}, () => "Account reset.");
};

loadAccount();
setInterval(loadAccount, 15000);
document.addEventListener("visibilitychange", () => { if (!document.hidden) loadAccount(); });
