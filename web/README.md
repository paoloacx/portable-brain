# Portable Brain web Beta

The Spanish/English two-path website and continuity agreement are published at https://portablebrain.mirloapps.es/ . The same-page selected-copy and optional receipt flow is also live. `main` triggers the existing Cloudflare build automatically.

## Available, with limits

- Build with the current assistant: creates a capability-aware request for an organized recoverable archive. It does not create or maintain that archive itself or connect the chosen storage.
- Move to another assistant: export instructions with source reconciliation, local JSON review/selection, delivery and optional read-only receipt comparison on one page.
- ES/EN pages and person-facing controls. Agent guidance is English; original personal content is not translated.
- 5 MB / 2,000 item limits, no preselection, source-only exclusion, dependency checks and inert text. Paused/completed/cancelled states stay unchanged; activation remains empty.
- One prepared selection has identical JSON bytes/identity across save, clipboard and file sharing until selection changes. A change invalidates the prepared result and receipt. Download/copy is not proof of delivery.
- Receipt comparison checks exact IDs/categories/states, context text hashes and declared gaps. A match remains a declaration, not proof of deep reading, provider memory or execution. Standalone receipt pages support previously saved copies.
- Five public read-only MCP tools/resources: export guide, receiving guide, continuity agreement, package schema and fictional example. They do not receive private packages or connect accounts.
- Continuity agreement included in requests and selected output. It defines a proposed maintained-archive profile, not demonstrated receiving-assistant compliance.
- No content uploads or storage of imported packages. Public pages offer opt-in GA4 visit measurement; local-copy and receipt screens never load Analytics. Only the analytics choice and optional analytics cookies are stored in the browser. Clear/reload discards page references, not external downloaded files or clipboard. Hosting receives technical page requests. This is not a general secret scanner.

The root Python/desktop prototype remains separate. Its schema is `0.1.0-draft`; the web schema/output is `0.1.3-draft`. The web normalizes validation of older 0.1.0/0.1.1/0.1.2 input without upgrading the root code. Receipt `0.1.0-draft` remains supported; the separate `0.1.1-draft` allows the MCP route. A comparator accepting that route is not a deployed private adapter.

## Build and tests

Development dependencies are not end-user requirements. From `web/`, install the package-lock dependencies with `npm ci`, install the Chromium build that the browser tests drive with `npx playwright install chromium`, then:

```sh
python3 restore-artifacts.py
node test-entry.mjs
node test-own-brain.mjs
node test-continuity-delivery.mjs
node test-journey.mjs
node test-bilingual.mjs
node test-worker.mjs
node test-sdk.mjs
node test-receipt.mjs
node test-receipt-ui.mjs
node test-mcp-receipt.mjs
node test-unknowns.mjs
node test-real-generated.mjs
```

`npm test` runs every `test-*.mjs` in order; `npm run test:private` runs only the private-scope ones. Both scripts are declared in `package.json`. Browser tests write inspection screenshots to a temporary directory (`BRAIN_SHOTS`, a fresh one under the system temp directory by default), so they need no prepared path.

`restore-artifacts.py` is the build. It writes the four checked binary/compiled artifacts (icons, `validator.js`, `receipt-app.js`) from `binary-assets.json`, `generated-artifacts.json` and `receipt-artifacts.json` after verifying their SHA-256, then applies the source trees in `web/sources/` (continuity, entries, consult) and the texts in `web/overlays/` (optional analytics, public MCP, saving and progress guidance), and finally rebuilds `site/_worker.js`. Everything it produces is plain text you can read and diff: edit `web/sources/` or `web/overlays/`, never `web/site/`, and run `python3 restore-artifacts.py`. It is a local reconstruction, not a deployment command. `update-public-data.py` embeds the guides; `make_worker.py` bundles the site and emits the analytics CSP for the pages listed in `overlays/analytics/measured.json`; `node build-validator.mjs` rebuilds validation after schema changes. `check-schemas.py` fails if the published schema drops a restriction the root schema requires. Preserve ES/EN agreement and original-data language.

The connected build command is `python3 web/restore-artifacts.py`; output is `web/site`. No new hosting project or billing is needed.

## Evidence, not promises

- [RECEIPT-CONTRACT.md](RECEIPT-CONTRACT.md): receipt declarations and independent comparison.
- [CONTINUITY-INTEGRATION.md](CONTINUITY-INTEGRATION.md): agreement delivery, five MCP resources and untested destination continuity.
- [PRIVATE-MCP.md](PRIVATE-MCP.md): local private stdio development, not a service or native private reception.
- [CONSULTATION.md](CONSULTATION.md): third path for consultation, manual grouping and revised local copies.

Tests cover 320/390/1440 in both languages, offline operation after load, inactive output, old-format input, selected identity, clipboard/download, refusal cases and no content requests/storage/overflow/errors. Native iPhone/Android file picking/sharing, nontechnical-user testing, maintained memory across chats, revision comparison and operational handoff remain unverified or pending. [Compatibility](../COMPATIBILIDAD.md) owns the consolidated operation matrix; [roadmap](../PLAN.md) owns intended capabilities.


## Optional public-page Analytics

GA4 `G-3V2RL7W2WC` measures only public landing, transfer-guide, own-brain and privacy pages, after explicit consent. Equal accept/reject choices and withdrawal are available in Spanish and English. Local-copy and receipt screens stay unmeasured and retain their strict CSP. Enhanced measurement is off. No package content, filenames, forms, URL query or fragments are sent. Consent and host-only `_pb_ga` cookies expire within 180 days. `web/restore-artifacts.py` applies the overlay after reconstruction and rebuilds the worker with a separate public-page CSP. See the public privacy pages for details.
