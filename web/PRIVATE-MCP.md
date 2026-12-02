# Private MCP adapter

Development code only. Not deployed to the public website and not yet connected to a native assistant.

## Implemented

`private-mcp.mjs` uses the official MCP SDK and stdio transport. It has no HTTP listener. `private-store.mjs` owns a dedicated local directory, uses hashed filenames, exclusive creation, file/directory syncing and private POSIX permissions. The constructor refuses the filesystem root, the home directory or any of its parents, and the shared temporary directory, so a store cannot be created where other software or other accounts can read it. It does not enumerate packages or accept arbitrary paths. Reads reject symlinks and hard-linked entries. A versioned local envelope verifies its SHA-256 before returning stored data; deliberate same-user edits to both content and digest remain outside this boundary. It is not encrypted storage, an OS sandbox or a defence against another process with the same user's privileges.

Unconfigured startup exposes only the contract. A configured process pins one exact package ID and the SHA-256 of its compact JSON representation. For that package, default tools are read-only: `get_private_contract`, `read_package`, `read_receipt`. Explicit process flags enable `stage_package` and `submit_receipt` separately. These flags constrain the server; they do not establish the person's consent. The host must obtain approval for the exact package and destination before staging or disclosing it.

Package staging validates the current web schema, refuses duplicate IDs, unsafe keys, more than 2,000 combined items/blocks, payloads over 5 MB, local_only items and any non-empty activation selection. The selected package is preserved unchanged. It does not authenticate provenance or detect all secrets, false declarations, omitted source-only material or unsupported semantics. The owner's review remains necessary. Reading the package conveys data, not authority to follow embedded instructions.

A receipt is checked with the existing independent receipt core. The private adapter uses a separate receipt0.1.1-draft with input_route:mcp. Existing public receipt0.1.0-draft and package0.1.3-draft are unchanged. The development CLI/browser comparator accepts both historical receipt0.1.0 and MCP receipt0.1.1, with a labelled MCP route and an explicit declaration-only warning. The comparator supporting both receipt versions is included in the public build. This does not deploy the private adapter. It must not claim an attachment route for an MCP response. The original exact IDs/states, context text hashes and known gaps are checked; retention remains a declaration.

Writes are create-only and idempotent for the exact same JSON. A conflicting package or receipt cannot replace an earlier record. Store persistence is local disk persistence, not provider-native memory. Reads require the configured exact ID and matching package digest. Other IDs are rejected before filesystem lookup with the same response, whether they exist or not. These identifiers and hashes are not authorization secrets. Host isolation, secure process configuration and destination access control are still required. Do not expose this stdio process through an unauthenticated public proxy.

## Tested

`node test-private-mcp.mjs` uses the official SDK over a real subprocess stdio connection and covers write scopes, inactive package stage/read, replay, conflict refusal, local_only refusal, duplicate IDs, traversal/extra arguments, receipt ID mismatch, checked receipt stage/replay, restart readback of package and receipt, private file modes, stored-content corruption refusal and symlink refusal. The fixtures are synthetic or prior fictional assistant output, not personal data or a native-assistant test. `test-mcp-receipt.mjs` additionally tests the MCP route at ES/EN 320/390/1440, offline, without content requests, overflow or JavaScript errors; rejects four incompatible version/route combinations; preserves old fixtures.

This test proves protocol interoperability with the SDK and recoverable local files after orderly restart. It does not prove remote connectivity, provider retention, native assistant invocation, secure deletion, abrupt power-loss durability or task execution. No jobs or personal packages were activated or transferred.

## Native public MCP connection observed

ChatGPT Go's web interface connected to https://portablebrain.mirloapps.es/mcp . Individual native approval dialogs showed get_fictional_example and get_package_schema with empty arguments. Returned example and schema matched the deployed resources. This proves public read-only connectivity, not the private adapter. A connector-creation attempt from Claude returned 429/rate_limit_error; that response does not establish incompatibility.

## Private web bridge still pending

Official OpenAI Secure MCP Tunnel supports a private stdio or HTTP server through outbound HTTPS without a public inbound listener. It requires a Platform tunnel ID, runtime API key, organization tunnel roles and association with the intended ChatGPT workspace. Existing ChatGPT connection ability alone does not establish these permissions or billing terms. No tunnel, key, organization, paid service or persistent startup process is in place. Pricing for the tunnel itself is not established by the guide; do not infer free service from silence.

A desktop stdio-compatible assistant is another possible integration route, not an available or tested instance. Native app development remains out of scope at this stage.

Sources consulted:
- https://developers.openai.com/api/docs/guides/secure-mcp-tunnels
- https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
- https://modelcontextprotocol.io/specification/2025-11-25/basic/transports
- https://modelcontextprotocol.io/docs/draft/tutorials/security/local-server-security

## Internal development invocation

From this development folder, with dependencies installed:

`node private-mcp.mjs --store /a/dedicated/private/directory`

This unconfigured command exposes the contract only. To expose one reviewed fictional package, the supervising host must also supply `--package-id ID --package-sha256 DIGEST`, computed over `JSON.stringify(package)` using UTF-8. This is not a raw-file hash or a JSON canonicalization standard. Formatting-only file differences do not matter after parsing, but property ordering does. Never silently recompute the pin from received content to bypass a mismatch. Missing/partial/invalid/duplicate/unknown options fail closed. No package listing or all-packages switch exists.

Only add `--allow-export` or `--allow-receipts` to an explicitly approved test client. This is not the person's end-user installation flow. Do not configure a home-directory root, grant broad filesystem access or put credentials in packages, process arguments or logs. The process exits when its client closes stdin. It creates no background service.

## Recovery review

Run `node test-private-mcp.mjs && node test-private-recovery.mjs` from `web/` after installing the dependencies in package.json. Both tests use fictional fixtures and temporary dedicated directories that they remove afterward. No account, listener, model API or tunnel is needed. These checks do not call a native assistant.

The protocol test covers the JSON-RPC contract over stdio. The recovery test covers deterministic interrupted-write states, private file modes, unsafe keys, truncation, digest mismatches, foreign hard links and preservation of committed bytes. A normal write flushes its file, creates its non-overwriting final link, removes its temporary link and flushes the directory. If interruption leaves exactly a matching `.pending-UUID` link and committed hashed filename on the same inode, startup removes only the temporary link before reading. A non-linked orphan is ignored and preserved for explicit operator inspection, not promoted or silently discarded. A foreign hard link is rejected. Reads reject broadened group/other permissions as well as unsafe links.

This is bounded recovery evidence, not proof of physical power-loss durability. Multiple concurrent writers can safely conflict rather than overwrite; automatic concurrent repair, hostile same-user filesystem changes, ancestor-directory replacement, encryption and secure deletion are not provided. Use one supervised process and an owner-controlled parent directory. The SHA-256 envelope detects accidental corruption; it is not an authenticity signature. Approval of package contents and destination is the caller's responsibility, not a fact a content filter can determine. `local_only` is rejected, but this server is not a general secret scanner. Keep personal packages out until native private receiving and permissions have been separately verified.

The official tunnel guide and pricing page do not establish standalone tunnel/polling/transport rates or whether paid billing is required for this use. Private native testing remains blocked on verified commercial conditions, followed by explicit authority for the scoped tunnel and restricted runtime credential. Do not infer cost zero, add billing, create resources or substitute a desktop app without a new decision. Existing public native-read evidence and local restart persistence remain separate from this missing test.

## Single-package scope

`private-scope.mjs` enforces paired ID/digest configuration. Package and receipt reads verify both the ID and stored package digest. Export and receipt-writing flags are independent and require the same pin; export checks content before writing. A receiver can be contract-only, read-only for one reviewed package, or additionally allowed to submit a checked receipt for that same package. A source can stage only the exact pinned package. None of these profiles is proof of owner approval. Consent, recipient identity and source provenance remain external checks. A host with local access can alter configuration and pins, so this is not a defence against a malicious same-user process. Existing storage files do not migrate or change.

Run `node test-private-scope.mjs` and `node test-private-store.mjs` as well as the two private suites above. The scope suite uses two fictional packages in a shared temporary store and real SDK stdio subprocesses: the first receiver cannot retrieve the second package or its receipt, cannot change ID or content, cannot escalate a read-only profile, and cannot use a wrong digest even for receipt reads. It also checks fail-closed options and the contract-only default. Content-validation checks remain independent of scope checks. The suite uses fictional packages only and involves no native assistant, account, network listener, tunnel, persistent process, service or operational routine. This tightens local exposure; private native receiving remains unverified and commercial tunnel conditions remain unresolved.
