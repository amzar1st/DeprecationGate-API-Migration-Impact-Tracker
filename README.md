# DeprecationGate — API Migration Impact Tracker

Evidence-backed API migration reviews using independent GenLayer validators.

- **Live app:** https://deprecationgate.wirymink515.chatgpt.site
- **Contract:** `0x22BD789270e8c794b223b8D906fB13e783460573`
- **Network:** GenLayer Studionet, chain ID **61999**
- **Deployment:** https://explorer-studio.genlayer.com/tx/0x07db6754798a2984e4cc6bfd0bad0acfae2d90551665a7734f9b831769d7d5ea
- **Built-in-wallet interaction:** https://studio.genlayer.com/contracts?import-contract=0x22BD789270e8c794b223b8D906fB13e783460573

## The trust problem

A provider's migration guide applies differently to each integration. A maintainer or single AI can overlook an affected endpoint, invent a sunset date, or assert compatibility without evidence. DeprecationGate creates an immutable review record linking a declared integration to verified provider documentation and independent validator judgments.

The MVP supports **GitHub REST API** integrations. It assesses documented compatibility, not actual runtime behavior. Integration testing is still required.

## Use the app with Studio's built-in wallet

1. Open **New assessment**, load the example or supply your integration manifest.
2. Click **Register in Studio**. Copy `manifest_json` and open the deployed contract using the dialog link.
3. In Studio, click Run, expand `register_integration`, paste the input and send using the built-in account in **Normal (Full Consensus)** mode. Do not deploy another instance.
4. Copy the transaction hash into the app's **Activity** page. Track consensus, successful execution and finalization. The onchain record ID is shown with the result.
5. Enter that integration ID in the form and provide official-source excerpts. Click **Assess in Studio**, copy `integration_id` and `evidence_json`, and execute `assess` using the same built-in account.
6. Track its hash in Activity. The finalized assessment appears in Overview; inspect quotations, affected components and deadlines, or export the complete JSON record.

No MetaMask is required. Studio's signer is confined to its own origin; the app prepares calls and independently tracks actual transactions rather than claiming an automatic wallet connection.

All writes stay in Studio. The website has no private-key input, generated signer, injected-wallet connection or MetaMask dependency. Public transaction metadata is stored per contract deployment.

Public reads and transaction tracking require no wallet. **Never submit API tokens, private configuration, personal information or confidential integration details. All contract inputs and results are public.**

## Inputs and outcomes

See [example manifest](public/example-manifest.json) and [verified example excerpt](public/example-evidence.json).

A manifest declares the provider, current and target versions, and up to eight components: ID, HTTP method, endpoint template, authentication method and consumed fields/behavior. Authentication values describe a method, never a credential. Each registration is immutable and owner-bound; edits require a new registration.

Evidence consists of 1–3 distinct official source URLs with contiguous verbatim excerpts of 40–5,500 characters. Include version context and applicable deadlines. Copy visible page text: collapsed endpoint lists are not visible to the renderer until expanded, so avoid quoting their hidden content. The contract accepts only the three exact supported official URLs.

| Outcome | Meaning |
| --- | --- |
| `ACTION_REQUIRED` | A documented change affects a component or its declared target migration. |
| `NO_DOCUMENTED_IMPACT` | No applicable change is established by the supplied excerpts. This is scoped evidence, not global assurance. |
| `INSUFFICIENT_EVIDENCE` | Integration details or documentation are incomplete, conflicting or ambiguous. |

Aggregate precedence: action required, then insufficient evidence, then no documented impact. A deadline is an explicit applicable date or `NOT_DOCUMENTED`; generic support policies and release dates do not justify inventing retirement dates.

## Why consensus matters

The leader and validators independently retrieve live official documentation. Every excerpt must match the rendered page after whitespace normalization. They agree on the complete source hash, so an updated or inconsistent page fails closed.

Each validator independently assesses every component. Deterministic checks enforce component coverage, valid verdicts and dates, bounded reasons, valid citation indices, verbatim quotations and aggregate consistency. Per-component IDs, verdicts and deadlines must agree. A further semantic audit checks applicable endpoint, version, authentication/field changes and omitted changes, while allowing different explanation wording. Both assessment and semantic audit request structured JSON.

Storage changes occur only after consensus. Unverifiable evidence, failed retrieval, invalid model output and consensus disagreement fail the transaction; they do not create a no-impact result. Accepted assessments append immutable manifests, excerpts, hashes and results to contract history.

## Contract API

| Method | Access | Arguments |
| --- | --- | --- |
| `register_integration` | write | `manifest_json: str`; returns immutable integration ID. |
| `assess` | owner-only write | `integration_id: str, evidence_json: str`; returns assessment ID. |
| `get_integration` | view | `integration_id: str`; owner and manifest. |
| `get_assessment` | view | `assessment_id: str`; complete assessment JSON. |
| `get_counts` | view | Integration and assessment counts. |
| `list_assessments` | view | `offset: int, limit: int`; bounded page, maximum 20. |

## Source and verification

- `contracts/deprecation_gate.py`: pinned GenVM runtime, manifest/evidence validation, authorization, live retrieval and custom consensus.
- `src/main.ts`: responsive TypeScript dashboard, Studio call preparation, live reads, filtering, exports and transaction tracking.
- `src/lifecycle.mjs`: lifecycle logic, including provisional-error rotations and execution-return ID decoding.
- `public/deployment.json`: exact contract address, deployment transaction and SHA-256 of deployed source.
- `tests/`: 20 deterministic contract tests and 7 transaction lifecycle tests. GenVM is mocked in unit tests; these do not establish live model accuracy.
- `docs/live-verification.json`: live source, deployment, state and quotation checks.
- `docs/TESTING.md`: live and automated test evidence and practical limits.
- `docs/SUBMISSION.md`: Project Explorer text, links and reviewer walkthrough.

## Develop

Requires Node.js 22+ and Python 3.11+. Deterministic Python tests need no third-party packages.

```sh
npm ci
npm test
npm run build
npm run dev
node scripts/check-contract.mjs
node scripts/verify-live.mjs
```

The site is a static Vite application with no application backend. Public state is in GenLayer. Studio signs writes and estimates their fees through its built-in account. The dashboard performs public reads and receipt tracking without signing or fee deposits. Consensus rotations and successful execution are distinguished from finalization.

The deployed source is already configured. Do not redeploy unchanged code. Deploy changed source through Studio's built-in wallet, verify successful finalization and byte-for-byte source equality, then update the deployment manifest.

## Official references

- [GitHub REST breaking changes](https://docs.github.com/en/rest/about-the-rest-api/breaking-changes)
- [GitHub API versions](https://docs.github.com/en/rest/about-the-rest-api/api-versions)
- [GitHub REST authentication](https://docs.github.com/en/rest/authentication/authenticating-to-the-rest-api)
- [GenLayer networks](https://docs.genlayer.com/developers/networks)
- [Custom validator functions](https://docs.genlayer.com/developers/intelligent-contracts/features/non-determinism)
- [Transaction lifecycle and writes](https://docs.genlayer.com/developers/decentralized-applications/writing-data)

## Limits and continued development

Studionet is a development network and may reset state; this is not a production-network release or a security audit. Declared manifests are not independently attested against application code. Evidence coverage is limited to submitted excerpts. Live sources can change; strict snapshot matching deliberately rejects inconsistency. Validator consensus can still be wrong and cannot prove runtime compatibility.

Next steps: commit-pinned provider archives, coverage-aware notice ingestion, CI-generated manifests, runtime-test evidence, additional providers, team challenge workflows, measured fee profiles and a supported signing bridge if Studio exposes one.

The initial prototype deployment is recorded separately in `docs/initial-prototype-deployment.json`; its address is superseded by the structured-output release above. No unchanged contract was redeployed.

MIT license; see [LICENSE](LICENSE).
