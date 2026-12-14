// Integration test against live GenLayer Studionet (real consensus,
// real LLM verdicts). Deploys a FRESH RiddleRush from throwaway
// accounts funded by the simulation faucet and exercises every path:
//   round A: wrong guess (fee grows pot) -> correct guess -> payout
//            verified by balance; unjudged guess fee refunded.
//   round B: short deadline -> wrong guess judged -> expire ->
//            fee refund + host seed reclaim, balances verified.
// Run: npm run test:integration   (~3-8 min; Studionet queue varies)
import { readFileSync } from "node:fs";
import { createAccount, createClient, isSuccessful } from "genlayer-js";
import { studionet } from "genlayer-js/chains";

const RPC = "https://studio.genlayer.com/api";
const GEN = 10n ** 18n;
const FEE = GEN / 10n;

function actor(name) {
  const account = createAccount();
  return { name, account, client: createClient({ chain: studionet, account }) };
}
const host = actor("host");
const bob = actor("bob");
const carol = actor("carol");
const dave = actor("dave");
const readClient = createClient({ chain: studionet });

async function fund(a, gen) {
  const res = await fetch(RPC, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "sim_fundAccount",
      params: [a.account.address, Number(gen * GEN)] }),
  }).then((r) => r.json());
  if (res.error) throw new Error("faucet failed: " + JSON.stringify(res.error));
  console.log(`funded ${a.name} ${a.account.address} with ${gen} GEN`);
}
for (const a of [host, bob, carol, dave]) await fund(a, 20n);

async function send(a, label, call) {
  const estimate = await a.client.estimateTransactionFeesForWrite(call);
  const hash = await a.client.writeContract({
    ...call, fees: { distribution: estimate.distribution, feeValue: estimate.feeValue },
  });
  const tx = await a.client.waitForFinalization({ hash, interval: 3000, retries: 120 });
  if (!isSuccessful(tx)) throw new Error(`${label} failed: ${tx.statusName}`);
  console.log(`${a.name} ${label} OK ${hash}`);
  return tx;
}
const read = (address, functionName, args = []) =>
  readClient.readContract({ address, functionName, args });
const balance = (a) => readClient.getBalance({ address: a.account.address });
const fmt = (wei) => `${Number(BigInt(wei)) / 1e18} GEN`;

const code = readFileSync(new URL("../../contracts/riddle_rush.py", import.meta.url));
const deployEstimate = await host.client.estimateTransactionFees();
const deployHash = await host.client.deployContract({
  code, args: [],
  fees: { distribution: deployEstimate.distribution, feeValue: deployEstimate.feeValue },
});
const deployTx = await host.client.waitForFinalization({ hash: deployHash, interval: 3000, retries: 120 });
if (!isSuccessful(deployTx)) throw new Error("deploy failed");
const address = deployTx.data?.contract_address ?? deployTx.to_address;
console.log("deployed RiddleRush:", address);

const QUESTION = "I have keys but open no locks. I have space but no room. You can enter, but you cannot go inside. What am I?";
const CRITERIA =
  "CORRECT when the answer names a computer keyboard, in any language, " +
  "with synonyms, articles, extra words, and spelling variants allowed. " +
  "A piano, a typewriter, or a map is INCORRECT. More than one distinct " +
  "guess in a single answer is INCORRECT.";

// --- round A: wrong guess grows pot, first correct takes all -------------
await send(host, "create_round A", {
  address, functionName: "create_round",
  args: ["Keys and space", QUESTION, CRITERIA, FEE, 3600], value: 2n * GEN,
});
await send(bob, "submit_guess (piano)", {
  address, functionName: "submit_guess", args: [0, "a piano"], value: FEE,
});
await send(dave, "submit_guess (unjudged)", {
  address, functionName: "submit_guess", args: [0, "a typewriter"], value: FEE,
});
await send(host, "judge_guess 0", { address, functionName: "judge_guess", args: [0] });
let g0 = await read(address, "get_guess", [0]);
console.log("guess 0 verdict:", g0.verdict, "|", g0.verdict_reason);
if (g0.verdict !== "INCORRECT") throw new Error("expected INCORRECT for piano");
let r0 = await read(address, "get_round", [0]);
console.log("pot after wrong guess:", fmt(r0.pot));
if (BigInt(r0.pot) !== 2n * GEN + FEE) throw new Error("pot did not grow by fee");

await send(carol, "submit_guess (keyboard)", {
  address, functionName: "submit_guess", args: [0, "a computer keyboard"], value: FEE,
});
const carolBefore = await balance(carol);
await send(host, "judge_guess 2", { address, functionName: "judge_guess", args: [2] });
let g2 = await read(address, "get_guess", [2]);
console.log("guess 2 verdict:", g2.verdict, "|", g2.verdict_reason);
if (g2.verdict !== "CORRECT") throw new Error("expected CORRECT for keyboard");
r0 = await read(address, "get_round", [0]);
console.log("round A status:", r0.status, "payout:", fmt(r0.payout), "winner:", r0.winner);
if (r0.status !== "WON" || BigInt(r0.payout) !== 2n * GEN + 2n * FEE)
  throw new Error("payout mismatch");
const carolAfter = await balance(carol);
console.log("carol balance delta:", fmt(carolAfter - carolBefore));
if (carolAfter - carolBefore !== 2n * GEN + 2n * FEE)
  throw new Error("winner balance delta mismatch");

// unjudged guess fee comes back
const daveBefore = await balance(dave);
await send(dave, "claim_refund 1", { address, functionName: "claim_refund", args: [1] });
const daveAfter = await balance(dave);
console.log("dave refund delta:", fmt(daveAfter - daveBefore));
if (daveAfter - daveBefore < FEE - GEN / 100n) throw new Error("dave refund missing");

// --- round B: nobody solves it, expire, everyone refunded ----------------
await send(host, "create_round B", {
  address, functionName: "create_round",
  args: ["Echo riddle", "I speak without a mouth and hear without ears. I have no body, but I come alive with wind. What am I?",
    "CORRECT when the answer names an echo, in any language, synonyms and spelling variants allowed. A shadow or a ghost is INCORRECT.",
    FEE, 90],
  value: 1n * GEN,
});
await send(bob, "submit_guess (shadow)", {
  address, functionName: "submit_guess", args: [1, "a shadow"], value: FEE,
});
await send(host, "judge_guess 3", { address, functionName: "judge_guess", args: [3] });
let g3 = await read(address, "get_guess", [3]);
console.log("guess 3 verdict:", g3.verdict, "|", g3.verdict_reason);
if (g3.verdict !== "INCORRECT") throw new Error("expected INCORRECT for shadow");

console.log("waiting for round B deadline…");
await new Promise((r) => setTimeout(r, 100_000));
await send(host, "expire_round 1", { address, functionName: "expire_round", args: [1] });
const bobBefore = await balance(bob);
await send(bob, "claim_refund 3", { address, functionName: "claim_refund", args: [3] });
const bobAfter = await balance(bob);
console.log("bob refund delta:", fmt(bobAfter - bobBefore));
if (bobAfter - bobBefore < FEE - GEN / 100n) throw new Error("bob refund missing");
const hostBefore = await balance(host);
await send(host, "claim_seed 1", { address, functionName: "claim_seed", args: [1] });
const hostAfter = await balance(host);
console.log("host seed delta:", fmt(hostAfter - hostBefore));
if (hostAfter - hostBefore < GEN - GEN / 100n) throw new Error("host seed missing");

const finalBalance = await read(address, "contract_balance");
console.log("final contract balance:", fmt(finalBalance));
if (BigInt(finalBalance) !== 0n) throw new Error("contract balance not zero");
console.log("integration test PASSED — all paths, balances verified");
