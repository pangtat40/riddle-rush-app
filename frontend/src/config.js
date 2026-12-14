// Typed deployment config (schema inspected via genvm-lint + live
// readContract before wiring this UI).
export const CONFIG = {
  chainId: 61999,
  chainName: "GenLayer Studionet",
  rpcUrl: "https://studio.genlayer.com/api",
  contractAddress: "0xA4Dae3C9818bC1e8F8E06f657D331545E267299F",
  explorerUrl:
    "https://explorer-studio.genlayer.com/address/0xA4Dae3C9818bC1e8F8E06f657D331545E267299F",
  repoUrl: "https://github.com/pangtat40/riddle-rush-app",
  // Write methods (payable marked): create_round*, submit_guess*,
  // judge_guess, expire_round, claim_seed, claim_refund.
  // Views: round_count, guess_count, get_round, get_guess,
  // contract_balance.
};
