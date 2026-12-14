import { createAccount, createClient, isSuccessful } from "genlayer-js";
import { studionet } from "genlayer-js/chains";
import { CONFIG } from "./config.js";

const GEN = 10n ** 18n;
const $ = (id) => document.getElementById(id);
const readClient = createClient({ chain: studionet });
let wallet = null; // { account, client }
let rounds = [];
let guesses = [];

const fmtGen = (wei) => {
  const v = BigInt(wei ?? 0);
  const whole = v / GEN;
  const frac = ((v % GEN) * 10000n) / GEN;
  return frac === 0n ? `${whole}` : `${whole}.${String(frac).padStart(4, "0").replace(/0+$/, "")}`;
};
const parseGen = (s) => {
  const [w, f = ""] = String(s).trim().split(".");
  return BigInt(w || "0") * GEN + BigInt((f + "000000000000000000").slice(0, 18) || "0");
};
const short = (a) => (a ? `${a.slice(0, 6)}…${a.slice(-4)}` : "—");
const when = (ts) => (Number(ts) ? new Date(Number(ts) * 1000).toLocaleString() : "—");
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[c]));
const mine = (addr) =>
  wallet && addr && wallet.account.address.toLowerCase() === addr.toLowerCase();

function logTx(label, state, detail = "") {
  const el = document.createElement("div");
  el.className = `tx tx-${state}`;
  el.innerHTML = `<strong>${esc(label)}</strong> <span class="badge">${esc(state)}</span> ${esc(detail)}`;
  $("txlog").prepend(el);
  return el;
}

// --- demo wallet ------------------------------------------------------------
function loadWallet() {
  const pk = localStorage.getItem("riddle-rush-demo-pk");
  if (pk) setWallet(pk);
}
function setWallet(pk) {
  const account = createAccount(pk);
  wallet = { account, client: createClient({ chain: studionet, account }) };
  $("wallet-status").innerHTML =
    `Demo wallet <code>${account.address}</code> — throwaway, Studionet only. ` +
    `Never send real funds to it.`;
  refreshBalance();
  render();
}
async function refreshBalance() {
  if (!wallet) return;
  try {
    const bal = await readClient.getBalance({ address: wallet.account.address });
    $("wallet-balance").textContent = `${fmtGen(bal)} GEN`;
  } catch { $("wallet-balance").textContent = "?"; }
}
$("btn-wallet").onclick = () => {
  let pk = localStorage.getItem("riddle-rush-demo-pk");
  if (!pk) {
    const bytes = crypto.getRandomValues(new Uint8Array(32));
    pk = "0x" + [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
    localStorage.setItem("riddle-rush-demo-pk", pk);
  }
  setWallet(pk);
  logTx("Demo wallet ready", "finalized", wallet.account.address);
};
$("btn-fund").onclick = async () => {
  if (!wallet) return alert("Create the demo wallet first.");
  const el = logTx("Fund demo wallet (Studionet simulation faucet)", "submitted");
  try {
    const res = await fetch(CONFIG.rpcUrl, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "sim_fundAccount",
        params: [wallet.account.address, Number(20n * GEN)] }),
    });
    const body = await res.json();
    if (body.error) throw new Error(JSON.stringify(body.error));
    el.className = "tx tx-finalized";
    el.querySelector(".badge").textContent = "finalized";
    await refreshBalance();
  } catch (e) {
    el.className = "tx tx-failed";
    el.querySelector(".badge").textContent = "failed";
    el.append(` ${e.message}`);
  }
};

// --- reads (view calls, no wallet needed) -----------------------------------
async function read(fn, args = []) {
  return readClient.readContract({ address: CONFIG.contractAddress, functionName: fn, args });
}
async function refresh() {
  $("status").textContent = "Reading contract…";
  try {
    const [nr, ng] = await Promise.all([read("round_count"), read("guess_count")]);
    rounds = await Promise.all(
      Array.from({ length: Number(nr) }, (_, i) => read("get_round", [i])));
    guesses = await Promise.all(
      Array.from({ length: Number(ng) }, (_, i) => read("get_guess", [i])));
    $("status").textContent =
      `${nr} rounds · ${ng} guesses · contract ${short(CONFIG.contractAddress)} on ${CONFIG.chainName}`;
    render();
  } catch (e) {
    $("status").textContent = `Read failed: ${e.message}`;
  }
  refreshBalance();
}

function roundActions(r, id) {
  const now = Math.floor(Date.now() / 1000);
  const btns = [];
  if (r.status === "OPEN" && now < Number(r.deadline))
    btns.push(`<button data-act="guess" data-id="${id}">✍️ Answer (fee ${fmtGen(r.entry_fee)} GEN)</button>`);
  if (r.status === "OPEN" && now >= Number(r.deadline))
    btns.push(`<button data-act="expire_round" data-id="${id}">Expire round</button>`);
  if (r.status === "EXPIRED" && mine(r.host) && !r.seed_claimed)
    btns.push(`<button data-act="claim_seed" data-id="${id}">Claim seed back (${fmtGen(r.seed)} GEN)</button>`);
  return btns.join(" ");
}

function guessActions(g, id) {
  const r = rounds[Number(g.round_id)];
  const btns = [];
  if (!g.verdict && r && r.status === "OPEN")
    btns.push(`<button data-act="judge_guess" data-id="${id}">⚖ Judge (validators + LLM)</button>`);
  const refundable = r && !g.refunded &&
    (r.status === "EXPIRED" || (r.status === "WON" && !g.verdict));
  if (refundable && mine(g.player))
    btns.push(`<button data-act="claim_refund" data-id="${id}">Claim fee refund (${fmtGen(g.fee)} GEN)</button>`);
  return btns.join(" ");
}

function render() {
  $("rounds").innerHTML = rounds.map((r, i) => `
    <article class="card">
      <h3>#${i} ${esc(r.title)}
        <span class="badge badge-${esc(r.status.toLowerCase())}">${esc(r.status)}</span></h3>
      <p><strong>${esc(r.question)}</strong></p>
      <p class="muted"><strong>What counts as correct:</strong> ${esc(r.criteria)}</p>
      <ul class="stats">
        <li>Pot <strong>${fmtGen(r.pot)} GEN</strong></li>
        <li>Entry fee <strong>${fmtGen(r.entry_fee)} GEN</strong></li>
        <li>Guesses <strong>${r.judged}/${r.guesses} judged</strong></li>
        <li>Deadline <strong>${when(r.deadline)}</strong></li>
        <li>Host <code>${short(r.host)}</code>${mine(r.host) ? " (you)" : ""}</li>
        ${r.status === "WON" ? `<li>Winner <code>${short(r.winner)}</code> took <strong>${fmtGen(r.payout)} GEN</strong></li>` : ""}
      </ul>
      <div class="row">${roundActions(r, i)}</div>
      <div class="guesses">
        ${guesses.map((g, gid) => Number(g.round_id) !== i ? "" : `
          <div class="guess">
            <strong>Guess #${gid}</strong>
            ${g.verdict
              ? `<span class="badge badge-${esc(g.verdict.toLowerCase())}">${esc(g.verdict)}</span>`
              : `<span class="badge">PENDING</span>`}
            by <code>${short(g.player)}</code>${mine(g.player) ? " (you)" : ""}
            ${g.refunded ? "· fee refunded" : ""}<br>
            “${esc(g.answer)}”
            ${g.verdict_reason ? `<div class="muted">Judge: ${esc(g.verdict_reason)}</div>` : ""}
            <div class="row">${guessActions(g, gid)}</div>
          </div>`).join("") || '<p class="muted">No guesses yet — be the first.</p>'}
      </div>
    </article>`).join("") || '<p class="muted">No rounds yet — host the first one below.</p>';
}

// --- writes (transactions; demo wallet required) ----------------------------
async function write(label, functionName, args, value = 0n) {
  if (!wallet) { alert("Create + fund the demo wallet first (step 1)."); return; }
  const el = logTx(label, "submitted");
  try {
    const call = { address: CONFIG.contractAddress, functionName, args, value };
    const estimate = await wallet.client.estimateTransactionFeesForWrite(call);
    const hash = await wallet.client.writeContract({
      ...call, fees: { distribution: estimate.distribution, feeValue: estimate.feeValue },
    });
    el.querySelector(".badge").textContent = "pending";
    el.className = "tx tx-pending";
    el.append(` tx ${short(hash)} — waiting for consensus finalization…`);
    const tx = await wallet.client.waitForFinalization({ hash, interval: 3000, retries: 120 });
    const ok = isSuccessful(tx);
    el.className = ok ? "tx tx-finalized" : "tx tx-failed";
    el.querySelector(".badge").textContent = ok ? "finalized" : "failed";
    if (!ok) el.append(` ${tx.statusName ?? ""}/${tx.txExecutionResultName ?? ""}`);
  } catch (e) {
    el.className = "tx tx-failed";
    el.querySelector(".badge").textContent = "failed";
    el.append(` ${e.message}`);
  }
  await refresh();
}

document.addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-act]");
  if (!btn) return;
  const id = Number(btn.dataset.id);
  const act = btn.dataset.act;
  if (act === "guess") {
    const r = rounds[id];
    const answer = prompt(`Your answer (entry fee ${fmtGen(r.entry_fee)} GEN):`, "");
    if (answer && answer.trim())
      write(`Answer round #${id}`, "submit_guess", [id, answer.trim()], BigInt(r.entry_fee));
  } else {
    write(`${act} #${id}`, act, [id]);
  }
});

$("create-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  write("Create round", "create_round", [
    f.get("title"), f.get("question"), f.get("criteria"),
    parseGen(f.get("fee")), Number(f.get("duration")),
  ], parseGen(f.get("seed")));
});
$("btn-refresh").onclick = refresh;

loadWallet();
refresh();
