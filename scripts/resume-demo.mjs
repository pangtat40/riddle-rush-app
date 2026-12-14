// Resume the production demo after a transient Studionet RPC error
// interrupted scripts/demo.mjs. Contract + round 0 + bob's piano guess
// already landed; demo account keys were in-process throwaways, so this
// uses fresh accounts (judge_guess is permissionless; rounds 1-2 get a
// new host). Run: node scripts/resume-demo.mjs
import { writeFileSync } from "node:fs";
import { createAccount, createClient, isSuccessful } from "genlayer-js";
import { studionet } from "genlayer-js/chains";

const RPC = "https://studio.genlayer.com/api";
const GEN = 10n ** 18n;
const FEE = GEN / 10n;
const address = "0xA4Dae3C9818bC1e8F8E06f657D331545E267299F";
const deployHash = "0x369d0df84438ae41ad7b606d8696ef276540f0e7956d172fe5f98750c38ae502";

function actor(name) {
  const account = createAccount();
  return { name, account, client: createClient({ chain: studionet, account }) };
}
const host = actor("host2");
const bob = actor("bob2");
const carol = actor("carol2");
const readClient = createClient({ chain: studionet });

async function retry(label, fn, tries = 6) {
  for (let i = 1; ; i++) {
    try { return await fn(); }
    catch (e) {
      if (i >= tries) throw e;
      console.log(`${label}: transient error (${e.message?.slice(0, 80)}), retry ${i}`);
      await new Promise((r) => setTimeout(r, 8000));
    }
  }
}
async function fund(a, gen) {
  const res = await retry("fund", async () => {
    const r = await fetch(RPC, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "sim_fundAccount",
        params: [a.account.address, Number(gen * GEN)] }),
    }).then((x) => x.json());
    if (r.error) throw new Error(JSON.stringify(r.error));
    return r;
  });
  console.log(`funded ${a.name} ${a.account.address} with ${gen} GEN`);
}
for (const a of [host, bob, carol]) await fund(a, 20n);

async function send(a, label, call) {
  return retry(label, async () => {
    const estimate = await a.client.estimateTransactionFeesForWrite(call);
    const hash = await a.client.writeContract({
      ...call, fees: { distribution: estimate.distribution, feeValue: estimate.feeValue },
    });
    const tx = await a.client.waitForFinalization({ hash, interval: 3000, retries: 120 });
    if (!isSuccessful(tx)) throw new Error(`${label} failed: ${tx.statusName}`);
    console.log(`${a.name} ${label} OK ${hash}`);
    return tx;
  });
}
const read = (fn, args = []) =>
  retry("read " + fn, () => readClient.readContract({ address, functionName: fn, args }));
const balance = (a) => retry("balance", () => readClient.getBalance({ address: a.account.address }));
const fmt = (wei) => `${Number(BigInt(wei)) / 1e18} GEN`;

// --- round 0: judge bob's piano, then carol wins ---------------------------
await send(host, "judge_guess 0", { address, functionName: "judge_guess", args: [0] });
console.log("guess 0:", JSON.stringify(await read("get_guess", [0])));
await send(carol, "submit_guess keyboard", {
  address, functionName: "submit_guess", args: [0, "It's a computer keyboard!"], value: FEE,
});
const carolBefore = await balance(carol);
await send(host, "judge_guess 1", { address, functionName: "judge_guess", args: [1] });
console.log("guess 1:", JSON.stringify(await read("get_guess", [1])));
const r0 = await read("get_round", [0]);
console.log("round 0:", r0.status, "payout", fmt(r0.payout), "winner", r0.winner);
const carolDelta = (await balance(carol)) - carolBefore;
console.log("carol payout delta:", fmt(carolDelta));
if (r0.status !== "WON" || carolDelta !== 2n * GEN + 2n * FEE)
  throw new Error("round 0 payout mismatch");

// --- round 1: open for visitors ---------------------------------------------
await send(host, "create_round 1 (open)", {
  address, functionName: "create_round",
  args: ["The echo",
    "I speak without a mouth and hear without ears. I have no body, but I come alive with wind. What am I?",
    "CORRECT when the answer names an echo, in any language, with synonyms, articles, extra words, and spelling variants allowed. A shadow, a ghost, or the wind itself is INCORRECT. More than one distinct guess in a single answer is INCORRECT.",
    FEE, 30 * 86400],
  value: 3n * GEN,
});

// --- round 2: expires unsolved, refunds --------------------------------------
await send(host, "create_round 2 (short)", {
  address, functionName: "create_round",
  args: ["River riddle",
    "What runs but never walks, has a mouth but never talks, has a bed but never sleeps?",
    "CORRECT when the answer names a river, in any language, synonyms and spelling variants allowed. A clock or a road is INCORRECT.",
    FEE, 90],
  value: 1n * GEN,
});
await send(bob, "submit_guess clock", {
  address, functionName: "submit_guess", args: [2, "a clock"], value: FEE,
});
await send(host, "judge_guess 2", { address, functionName: "judge_guess", args: [2] });
console.log("guess 2:", JSON.stringify(await read("get_guess", [2])));
console.log("waiting for round 2 deadline…");
await new Promise((r) => setTimeout(r, 100_000));
await send(host, "expire_round 2", { address, functionName: "expire_round", args: [2] });
const bobBefore = await balance(bob);
await send(bob, "claim_refund 2", { address, functionName: "claim_refund", args: [2] });
console.log("bob refund delta:", fmt((await balance(bob)) - bobBefore));
const hostBefore = await balance(host);
await send(host, "claim_seed 2", { address, functionName: "claim_seed", args: [2] });
console.log("host seed delta:", fmt((await balance(host)) - hostBefore));

const summary = {
  contract: address,
  deploy_tx: deployHash,
  explorer: `https://explorer-studio.genlayer.com/address/${address}`,
  rounds: await Promise.all([0, 1, 2].map((i) => read("get_round", [i]))),
  contract_balance: String(await read("contract_balance")),
};
writeFileSync(new URL("../deploy/production.json", import.meta.url),
  JSON.stringify(summary, null, 2));
console.log("contract balance (open round pot):", fmt(summary.contract_balance));
console.log("demo DONE — production.json written");
