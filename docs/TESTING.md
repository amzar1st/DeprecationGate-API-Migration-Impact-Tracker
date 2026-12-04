# Verification record

Final release: `0x22BD789270e8c794b223b8D906fB13e783460573`, GenLayer Studionet / 61999.

## Automated checks

`npm test`: **27 passing tests** (20 contract, 7 lifecycle). `npm run build`: TypeScript checking and production Vite build passed. `node scripts/check-contract.mjs`: live GenLayer schema generation passed.

Contract tests cover immutable registration, ownership, unique IDs, bounded manifests/evidence, authentication-method validation, authority allowlisting/SSRF, duplicate sources, verbatim quotations, component order and coverage, verdict aggregation, independent fetches, immutable evidence hashes/history, rejected source snapshots, unauthorized assessment, unverifiable excerpts, validator disagreement, semantic rejection, deadline agreement, wording independence and pagination bounds.

Lifecycle tests cover pending/accepted/finalized distinctions, failed execution, missing success data, cancellation, polling to finality, timeouts without resubmission, surfaced RPC failures, provisional execution-error rotations, and decoding exact record IDs from successful receipts.

These are deterministic unit tests using a mocked GenVM boundary. They do not prove live LLM accuracy or network reliability.

## Verified live transactions

All three final-release transactions were sent with Studio's built-in account `0xd410A16A05022918E5F8FBC0f4aCBA41AD86F00C`, in Normal (Full Consensus) mode. Each reached **FINALIZED / FINISHED_WITH_RETURN**. See `verified-transactions.json` for public RPC evidence, timestamps and validator votes.

| Operation | Transaction | Result |
| --- | --- | --- |
| Deployment | [0x07db…d5ea](https://explorer-studio.genlayer.com/tx/0x07db6754798a2984e4cc6bfd0bad0acfae2d90551665a7734f9b831769d7d5ea) | Finalized; deployed source equals the repository source byte for byte. |
| Register integration | [0xf098…1fbb](https://explorer-studio.genlayer.com/tx/0xf098e288e6a6aaa2b2dbef4550734d496346f2f92b76a962d3fce0a69ab01fbb) | Immutable integration #1. |
| Assess integration | [0xe863…f1b](https://explorer-studio.genlayer.com/tx/0xe863fcad908972c280506bf4c0755dd3e2f87c10a5a255055979369dbdf2ef1b) | Immutable assessment #1 with all three component outcome types. |

Assessment #1 uses a live-verified excerpt from GitHub's official breaking-changes guide:

| Component | Observed result |
| --- | --- |
| `legacy-rate` consumes removed `rate.limit` / `rate.remaining` fields | `ACTION_REQUIRED` |
| `repo-reader` consumes unrelated `name` / `full_name` fields | `NO_DOCUMENTED_IMPACT` |
| `unknown-rate` has unspecified current version and unknown consumed fields | `INSUFFICIENT_EVIDENCE` |

No applicable retirement deadline is documented in that excerpt, so each deadline is `NOT_DOCUMENTED`. Quorum consensus is verified, not unanimity. Validator disagreement and leader rotations can occur.

`node scripts/verify-live.mjs` independently checks chain identity, successful finality, byte-for-byte deployed source/hash agreement, finalized state, component coverage and quotation substrings. Its output is recorded in `live-verification.json`.

## Browser checks

Verified on the public website: live history reads; detail cards for all three results; quotation/source links; JSON export; Studio call preparation and copied manifest JSON; search and outcome filtering; missing-ID rejection without a write; tracking the built-in-wallet assessment transaction to finality with record ID #1. Screenshots and the downloaded JSON export are included alongside the RPC record.

The final app deliberately delegates all signing to Studio's built-in wallet. It has no private-key import or alternate account generator. Cross-origin automatic Studio wallet signing is not available; users paste prepared inputs in Studio and return the resulting hash to Activity. This boundary is visible in the app and README.

Responsive CSS is implemented. A separate mobile-device browser run was not performed. CI is provided for future pushes; a local passing run is not a claim that GitHub Actions has run.

## Fixes found during live testing

- Corrected fee timeout assumptions during the prototype; Studio handles final-release write fee estimation.
- Fixed async example loading and immutable registration-ID resolution.
- Corrected lifecycle handling: a provisional execution error during COMMITTING must continue tracking because consensus may rotate to a successful leader.
- Requested structured JSON for both independent assessment and semantic audit.
- Corrected example evidence: endpoint lists hidden inside collapsed sections are absent from rendered text. The final example uses a verified visible excerpt.
- Removed the alternate temporary-account path so every final-release write uses Studio's built-in wallet as requested.

The earlier prototype address is retained as historical development evidence only. Its deployment is superseded by the final release and is not the frontend's configured contract.

## Practical limits

Studionet can reset state and is not a production deployment. Models can disagree or be wrong. Documentation can change, and strict snapshot matching can fail. Evidence coverage remains limited to submitted excerpts; actual application runtime compatibility requires integration tests. No independent security audit is claimed.
