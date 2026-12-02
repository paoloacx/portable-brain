# Read-only receipt contract 0.1.0-draft

> Fictional test/contract evidence. See [README.md](README.md) for the current build.

A separate review receipt for Portable Brain packages 0.1.0 through 0.1.3. The package format is unchanged.

## Purpose

A receiving assistant can state which supplied items it read, which were unread or unsupported, which source gaps remain and what it can support about retention. This is not a native import or a task handoff. The original package and its identifiers are not rewritten.

`site/receipt.schema.json` defines structure; `site/receipt-guide.txt` tells a receiving assistant how to prepare the receipt only when the person requests it. `receipt-check.mjs` compares the receipt to the original locally. No account, network request or persistent memory write is part of this checker.

The person does not need to edit JSON. A receiving assistant may return a private attachment or a complete code block. The checker has a developer CLI and a local person-facing receipt comparison screen.

## Checked mechanically

- Literal case-sensitive package and item IDs; format version; exact original category and state.
- Every supplied memory, instruction and work appears once. Unknown or duplicate references fail.
- Hashes, when the recipient actually computes them, must match exact original UTF-8 context text. Null is allowed with an explicit limit. Work hashes remain null.
- Full/partial/unread declarations must agree with item review statuses. Full review means the supplied package only, never all historical sources.
- Coverage remains the source declaration. Reading all of a partial package does not make it a complete export.
- Missing references cover incomplete audit sources, deferred entries, unknown source totals, null original/observation dates and unknown triggers. The omissions collection is acknowledged without recovering excluded content.
- No activation, transferred permissions, operational effects or persistent write can be claimed in this read-only contract. Duration and cross-conversation availability remain unverified.

Known-gap references use existing source_ref strings or safe references `package:source.coverage`, `package:omissions`, `item:<ID>:recorded_at`, `item:<ID>:observed_at`, `item:<ID>:trigger`.

## What this cannot prove

A conforming receipt is a declaration. It cannot prove transport, deep reading, truthful retention, account-wide absence of effects, authorship or future obedience. Explanations can be incomplete even when all expected references exist. A hash proves a matching text string, not comprehension or permission. The checker does not inspect the receiving provider's memory/settings or create a grant.

The schema intentionally does not include original personal text. Free-form notes must not repeat private source material, excluded IDs or excluded content. Structural validation does not enforce this semantic privacy rule by itself. Do not publish real receipts by default.

## Local tests

`node test-receipt.mjs` validates a clearly labelled synthetic positive fixture, rejects mutations (ID case, missing/duplicate items, state changes, hidden gaps, false full read, hashes, persistent writes, activation, permissions, extra fields) and checks honest null/unverified/partial/unread routes. It asserts that comparison does not change the input package.

The generated `fixtures/receipt-synthetic-0.1.0.json` is deliberately synthetic. It is not a real receiving-assistant response or proof of an uploaded file. The actual receiving evidence and its limits are described in [COMPATIBILIDAD.md](../COMPATIBILIDAD.md).

No native persistent retention, app activation, source shutdown or provider-wide compatibility is implemented or certified.

## Real receiving-assistant check

A Claude Incognito conversation received the fictional 0.1.3 package, receipt schema and receipt guide as text, not as an attachment, and returned a complete JSON receipt (`fixtures/receipt-claude-0.1.0.json`) that passes the independent checker: exact literal package/item IDs, eight categories/states, six matching hashes and 16 missing references. It declared text input, conversation-only scope, unknown duration/cross-chat availability and no persistent write or activation. The visible response said it calculated hashes and the UI showed a command invocation; independent local hash comparison confirms the values but does not prove comprehension or a provider-wide effect audit.

This is a bounded real response, not a synthetic receipt. It does not establish file-only transport, native download, permanent memory, future obedience or universal provider support. No raw chat/account transcript is included in the repository.


## Web Beta 0.1.4: local receipt comparison

Spanish/English receipt pages let a person select the exact original copy and a separate receipt, or paste a complete receipt JSON code block. The original and receipt remain in the browser. A copy button prepares a receiving request with the public guide/schema and exact package ID, not the package contents. Results compare declared item IDs/categories/states/hashes, source gaps and retention scope, with original-language notes in expandable details. A positive result is explicitly a matching declaration, not proof of deep reading, permanent memory or an operational handoff.

The checker is one shared semantic core for CLI and browser, with locally generated schema validation and browser-native SHA-256. Both support package formats 0.1.0–0.1.3 without changing the package schema. An honest partial review with all items read may name an unread metadata section rather than invent unread items.

`node test-receipt-ui.mjs` covers ES/EN 320/390/1440: real fictional receipt, exact IDs and states, uppercase-ID rejection, file/paste routes, clipboard without original content, literal rendering of hostile note markup, clear/reload/language-change confirmation, size/unsafe-key rejection, offline comparison and no content requests/storage/errors/overflow. Native mobile file picking/sharing, real private receipts and permanent retention remain unverified.


## Web Beta 0.1.5: guided same-page journey

Review, selected output and receipt comparison stay on one page. The prepared selection has a stable identity and exact bytes across save/copy/share until the selection changes. Changes invalidate the previous receipt and produce a new identity. Two browser actions removed compared with 0.1.4: separate receipt-page navigation and choosing the supplied original again. Download names distinguish selections. The separate receipt page remains for reopening previously supplied files.

See `test-journey.mjs` for measurement, synthetic fixture scope and ES/EN 320/390/1440 tests. Original files remain unchanged, no content is uploaded or stored, tasks remain inactive and matching declarations do not prove permanent memory. Native mobile sharing, real operational handoff and native Windows/Mac remain pending. Current state is in README.md.
