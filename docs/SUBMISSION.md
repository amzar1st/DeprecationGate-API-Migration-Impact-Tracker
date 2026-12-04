# Project Explorer submission

**Project name:** DeprecationGate

**Tagline:** Evidence-backed API migration impact tracking.

**Suggested category:** Developer Tools (select the closest available primary tag).

**Suggested topics:** API migration, evidence verification.

**Logo:** `public/logo-512.png` — 512 × 512 PNG, below 2 MB.

## Description — under 1,000 characters

DeprecationGate helps developers determine whether documented API changes affect their integrations. Register an immutable manifest of GitHub REST endpoints, versions, authentication methods and consumed fields, then submit official migration excerpts. GenLayer validators independently retrieve the sources, verify quotations and evaluate each component. Consensus must cover applicability, verdicts and deadlines; explanation wording may differ. Results are ACTION_REQUIRED, NO_DOCUMENTED_IMPACT or INSUFFICIENT_EVIDENCE. The app displays supporting quotations, deadlines, source hashes and onchain review history. All signing uses GenLayer Studio's built-in wallet; the frontend prepares calls, reads finalized state and tracks transactions. Live evidence demonstrates all three component outcomes. Assessments cover supplied documentation; actual runtime behavior still requires integration testing.

## Links

- Website: https://deprecationgate.wirymink515.chatgpt.site
- Live assessment: https://deprecationgate.wirymink515.chatgpt.site/#assessment/1
- GitHub: https://github.com/amzar1st/DeprecationGate-API-Migration-Impact-Tracker
- Contract: https://explorer-studio.genlayer.com/address/0x22BD789270e8c794b223b8D906fB13e783460573
- Studio interaction: https://studio.genlayer.com/contracts?import-contract=0x22BD789270e8c794b223b8D906fB13e783460573
- Deployment: https://explorer-studio.genlayer.com/tx/0x07db6754798a2984e4cc6bfd0bad0acfae2d90551665a7734f9b831769d7d5ea
- Registration: https://explorer-studio.genlayer.com/tx/0xf098e288e6a6aaa2b2dbef4550734d496346f2f92b76a962d3fce0a69ab01fbb
- Assessment: https://explorer-studio.genlayer.com/tx/0xe863fcad908972c280506bf4c0755dd3e2f87c10a5a255055979369dbdf2ef1b

## Reviewer walkthrough

1. Open the live assessment. Verify the required-action, unrelated-endpoint and incomplete-manifest component results, with quotations and no invented deadline.
2. Expand immutable inputs and evidence hashes; export the assessment JSON.
3. Inspect `contracts/deprecation_gate.py`, its pinned runtime, source allowlist, authorization, quotation checks and independent leader/validator functions.
4. Compare deployed source with `public/deployment.json` and `docs/live-verification.json`.
5. Inspect finalized transaction evidence and `docs/TESTING.md`; run `npm ci && npm test && npm run build`.
6. Use New assessment to prepare a call for the deployed contract. Sign through Studio's built-in wallet, then track its hash in Activity. No MetaMask or private-key import is needed.

## Scope disclosure

The deployment is on **Studionet (61999)**, not Bradbury/Clarke production testnet. Signing is performed in Studio because its built-in wallet has no cross-origin signing API. The frontend prepares inputs and communicates with the deployed contract for public reads and transaction lifecycle tracking. No autonomous in-page Studio signing bridge, security audit, production readiness, adoption figures or runtime compatibility guarantee is claimed.
