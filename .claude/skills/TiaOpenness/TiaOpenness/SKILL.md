---
name: TiaOpenness
description: Operate the TiaOpenness bridge to Siemens TIA Portal V20 (Openness API). Use when the user wants to inspect a TIA project, export/import PLC blocks (SIMATIC SD or Simatic ML), compile a PLC, save the session, export/import HMI devices (Comfort/Unified), or convert HMI tag table XML exports to compact JSON. Two invocation paths: the MCP server (preferred, persistent attach) and the CLI (per-call subprocess).
---

# TiaOpenness — CLI and MCP server

`TiaOpenness.V20.exe` attaches to a running TIA Portal V20 instance via the Openness API and exposes inspect / export / import / compile / save operations. The same binary runs in two modes:

- **MCP server mode** (`TiaOpenness.V20.exe mcp-serve`) — long-lived JSON-RPC server over stdio. Attaches to TIA *once* on first project-touching tool call; reuses the session for all subsequent calls. ~10× faster than CLI for LLM-driven workflows. Configured in Claude Code via `.mcp.json` (see below); the LLM calls tools named `mcp__tia-openness__tia_*`.
- **CLI mode** (every other verb) — per-invocation subprocess. Each call pays the 1-3s attach cost. Use directly from shell, scripts, or as a fallback when the MCP server isn't running.

All output is JSON on stdout; logs and stack traces go to stderr. CLI exit code 0 = success.

For *authoring* block source (the `.s7dcl` / `.s7res` content itself — pragmas, NAMESPACE, cross-block refs, visibility rules) see the companion skill **simatic-sd**. This skill is about *operating the bridge*.

## When to use this skill

User asks to:
- list / inspect running TIA Portal processes or the project structure
- export a block, a software unit, or the whole tree to disk
- import a `.s7dcl` (SD) or `.xml` (Simatic ML) file into a PLC — one block or a whole directory (`import-dir`)
- detect which blocks changed since a previous export (`changes`, `export-unit-sd --changed-only`)
- audit a unit against the LibTe programming guideline (`audit`)
- compile a PLC and report errors
- save the open project or local session
- reflect on an undocumented `Siemens.Engineering.*` type (`probe-type`)
- list / export / import HMI devices (Comfort or Unified WinCC): screens, tag tables, connections, scripts, text lists
- convert HMI tag table XML exports to compact JSON (`convert-hmi-tags`)

**Prefer the MCP tools when they're available** (`mcp__tia-openness__*` will appear in your tool list after Claude Code is restarted with the `.mcp.json` in scope). They reuse one attached session across calls, so a 10-step authoring loop only pops the Openness Access dialog once.

## The executable

The skill ships its own copy:

```
C:\Users\Schuler\Downloads\tia-to-picd\.claude\skills\TiaOpenness\TiaOpenness\TiaOpenness.V20.exe
```

Use that path verbatim — don't rely on PATH. If the file is missing or you need to rebuild after a TIA upgrade, the source lives at `C:\Users\Schuler\source\repos\Claude\Skills\src\TiaOpenness\` and builds with:

```
dotnet build C:\Users\Schuler\source\repos\Claude\Skills\src\TiaOpenness\TiaOpenness.csproj -c Release
```

Each new build produces a new file hash → TIA Portal's "Openness Access" dialog will pop the first time you run it. The user must click "Yes" or "Yes, all" to approve. If you see `EngineeringSecurityException: ... operation has timed out`, ask the user to approve the dialog and retry.

## Prerequisites (check once per session if you're not sure)

1. **TIA Portal V20 is running.** Run `list-processes`; you should see at least one PID with a non-null `projectPath`. If `projectPath` is null the user hasn't opened a project yet.
2. **The user is in the `Siemens TIA Openness` Windows group.** Schuler is. If a clean machine, group membership is needed before any attach.
3. **The exe is allowed.** First run on a new hash pops the Openness Access prompt — needs user interaction.

## MCP server (preferred path for LLM-driven workflows)

The `mcp-serve` verb runs an MCP stdio server. JSON-RPC 2.0, newline-delimited frames. The server attaches to TIA Portal lazily — first project-touching tool call triggers the attach; subsequent calls reuse the same `TiaPortal` handle for the lifetime of the server process.

### Claude Code wiring

`.mcp.json` at the project root (already present in `C:\Users\Schuler\source\repos\Claude\Skills\.mcp.json`):

```json
{
  "mcpServers": {
    "tia-openness": {
      "command": "C:\\Users\\Schuler\\Downloads\\tia-to-picd\\.claude\\skills\\TiaOpenness\\TiaOpenness\\TiaOpenness.V20.exe",
      "args": ["mcp-serve"]
    }
  }
}
```

When Claude Code is restarted inside that directory, the server appears in the tool list as `mcp__tia-openness__tia_*`. To enable verbose stderr diagnostics during debugging, add `"--verbose"` to the `args` array (Claude Code surfaces server stderr in its MCP log panel).

### MCP tool ↔ CLI verb mapping

Each MCP tool is a thin wrapper over the matching CLI verb. Same input semantics, same output JSON, just delivered as a `tools/call` response wrapped in `{ "content": [{ "type": "text", "text": <serialized result> }] }` (with `"isError": true` added when the underlying verb's exit code is non-zero).

| MCP tool | CLI verb | Required inputs | Optional inputs |
|---|---|---|---|
| `tia_list_processes` | `list-processes` | — | — |
| `tia_list` | `list` | — | `pid` |
| `tia_export_block_sd` | `export-block-sd` | `plc`, `block`, `outdir` | `unit` |
| `tia_export_unit_sd` | `export-unit-sd` | `plc`, `unit`, `outdir` | `changed_only`, `baseline` |
| `tia_import_block_sd` | `import-block-sd` | `plc`, `path` | `unit` |
| `tia_import_dir` | `import-dir` | `plc`, `dir` | `unit` |
| `tia_changes` | `changes` | `plc`, `unit` | `baseline`, `out` |
| `tia_audit` | `audit` | `plc` | `unit` |
| `tia_export_block` | `export-block` | `plc`, `block`, `out_xml` | `unit` |
| `tia_export_unit` | `export-unit` | `plc`, `unit`, `outdir` | — |
| `tia_import_block` | `import-block` | `plc`, `in_xml` | `unit` |
| `tia_compile` | `compile` | `plc` | — |
| `tia_save` | `save` | — | — |
| `tia_probe_type` | `probe-type` | `type_full_name` | — |
| `tia_list_hmi` | `list-hmi` | — | `pid` |
| `tia_export_hmi` | `export-hmi` | `hmi`, `outdir` | `pid` |
| `tia_import_hmi` | `import-hmi` | `hmi`, `dir` | `pid` |
| `tia_convert_hmi_tags` | `convert-hmi-tags` | `input`, `outdir` | — |

The MCP `arguments` keys match the table above — e.g. for `tia_import_block_sd` pass `{ "plc": "X2_PLC_TheMaster", "unit": "xxThorsten", "path": "C:\\…\\FB_Counter.s7dcl" }`.

### MCP gotchas

- **Tool calls are serialized.** `TiaPortal` is not thread-safe, so the server processes one `tools/call` at a time. A second concurrent call waits.
- **One attach per server lifetime.** If the user closes TIA Portal mid-session, the cached session goes stale — the next tool call surfaces a Siemens exception. Restart Claude Code (which restarts the MCP server) to recover. Future polish: auto-reattach on stale-session detection.
- **No commit to multiuser server.** `tia_save` writes the local session only. Pushing to the multiuser server stays a TIA GUI action.
- **Openness Access dialog still applies.** First-ever launch of the rebuilt exe pops the prompt (new file hash). Once approved with "Yes, all", subsequent launches are silent.

## HTTP transport (for LAN / remote-client access)

By default the `mcp-serve` verb uses stdio (the Claude Code-launched-subprocess pattern). For accessing the bridge from a different machine on your network — e.g. a laptop running Claude Code that connects to TIA Portal on a workstation — switch the server to HTTP transport:

```
TiaOpenness.V20.exe mcp-serve --transport http --port 5283 --bind 0.0.0.0 --token <secret>
```

- `--port` is required.
- `--bind` accepts `0.0.0.0` (alias for HttpListener's `+`, all interfaces, default) or `127.0.0.1` (loopback only). Specific IPs also accepted.
- `--token` sets the bearer token clients must present. If omitted, a random GUID is generated and printed to stderr.

The server prints its listen URL and the token to stderr on startup. The endpoint is `http://<bind>:<port>/mcp/`; every request must carry `Authorization: Bearer <token>`. Auth failures return HTTP 401, malformed JSON returns 400, unknown methods or 405-violations return their respective statuses. Notifications return 202 with no body.

### One-time workstation setup

**URL ACL** — listening on `0.0.0.0`/`+` (all interfaces) requires a URL ACL. Run once in an *elevated* PowerShell:

```
netsh http add urlacl url=http://+:5283/mcp/ user=%USERNAME%
```

After that the server runs as your normal user without elevation.

**Firewall** — open the port for the private network profile only (don't expose to public networks):

```
netsh advfirewall firewall add rule name="TiaOpenness MCP" dir=in action=allow protocol=TCP localport=5283 profile=private
```

### Remote client (laptop) `.mcp.json`

```json
{
  "mcpServers": {
    "tia-openness": {
      "type": "http",
      "url": "http://workstation.local:5283/mcp/",
      "headers": { "Authorization": "Bearer <your-token>" }
    }
  }
}
```

Use the workstation's LAN hostname or IP. Validate with `curl` before launching Claude Code — POSTing an `initialize` request should return server info; a wrong token should return 401.

### Upgrading the bundled exe

The skill-folder copy at `C:\Users\Schuler\Downloads\tia-to-picd\.claude\skills\TiaOpenness\TiaOpenness\TiaOpenness.V20.exe` is locked while a Claude Code MCP child process is running it. To upgrade after a rebuild:

1. Exit Claude Code on the workstation (releases the file lock).
2. Run from a fresh terminal:
   ```
   Copy-Item C:\Users\Schuler\source\repos\Claude\Skills\src\TiaOpenness\bin\x64\Release\net48\TiaOpenness.V20.exe `
             C:\Users\Schuler\Downloads\tia-to-picd\.claude\skills\TiaOpenness\TiaOpenness\TiaOpenness.V20.exe -Force
   ```
3. Restart Claude Code. The first run pops the Openness Access dialog (new file hash) — approve "Yes, all".

If you need the HTTP transport right now without upgrading the bundled exe, run the source-built copy directly:
```
C:\Users\Schuler\source\repos\Claude\Skills\src\TiaOpenness\bin\x64\Release\net48\TiaOpenness.V20.exe `
  mcp-serve --transport http --port 5283 --bind 0.0.0.0 --token <secret>
```
That binary always reflects the latest build.

## CLI verbs (also reachable as MCP tools)

All flags work on every verb: `--verbose` (stderr diagnostics), `--pid <n>` (target a specific TIA process), `--dll-path <dir>` (override the V20 net48 path; default probes the registry).

### `list-processes`
Returns JSON `{ "processes": [ { pid, mode, withUserInterface, projectPath, attachedSessions } ] }`. Use to confirm TIA is up and a project is open.

### `list`
Auto-attaches (LocalSession first, single-user Project as fallback), then dumps the project tree:
```
{
  "sessionMode": "SingleUser" | "Multiuser",
  "projectPath": "...",
  "plcs": [
    { "name": "...", "deviceItemName": "...",
      "blocks": [ { name, number, type, programmingLanguage, isConsistent, modifiedDate } ],
      "units": [ { name, namespacePreset, blocks: [...] } ]
    }
  ]
}
```
`programmingLanguage` is `LAD` / `SCL` / `FBD` / `STL` / `GRAPH` / `DB`. `type` is `OB`, `FB`, `FC`, `GlobalDB`, `InstanceDB`, `ArrayDB`.

### `export-block-sd <plc> [unit] <block> <outdir>` — preferred for code blocks
Writes `<outdir>\<block>.s7dcl` and (if multilingual texts exist) `<outdir>\<block>.s7res`. Returns the produced document paths and a per-call `state` (`Success` / `PartialSuccess` / `Failure`). **Inconsistent blocks cannot be exported** — TIA throws `EngineeringTargetInvocationException: Inconsistent blocks and PLC data types (UDT) cannot be exported.` Run `compile <plc>` first if you hit this.

### `export-unit-sd <plc> <unit> <outdir> [--changed-only] [--baseline <manifest>]`
Bulk-exports every block of a software unit (recursing through all subgroups); writes one `.s7dcl` (+ optional `.s7res`) per block plus an enriched `_manifest.json`. Each manifest entry carries: `block`, `namespace`, `key` (namespace-qualified, the stable identity), `blockType`, `programmingLanguage`, `number`, `groupPath` (relative to the unit root, e.g. `800 Schuler Base Library/Math`), `headerAuthor`, `headerVersion`, the four change timestamps (`codeModified`, `interfaceModified`, `structureModified`, `parameterModified`, plus `modified`), `isConsistent`, and a content `fingerprint` (SHA-256 over the normalized `.s7dcl` + `.s7res`).

`--changed-only` re-exports only blocks whose change timestamps advanced versus the baseline manifest (default: the `_manifest.json` already in `<outdir>`; override with `--baseline`). Unchanged blocks keep their files and their prior manifest entry, so the written manifest is always a full snapshot. Result reports `exported` / `skipped` counts.

> Note: blocks that share a simple name but differ only by namespace (e.g. `Ex.LibTe_LIntToString` vs `LibTe_LIntToString`) collide on the same `<name>.s7dcl` filename — the later export overwrites the earlier, so that pair's on-disk source and fingerprint are unreliable. Rare; everything else round-trips cleanly.

### `import-block-sd <plc> [unit] <path-to-block.s7dcl>`
Pass the `.s7dcl` path; the CLI splits it into directory + base name and the importer picks up the sibling `.s7res` automatically. Uses `ImportDocumentOptions.Override`. Returns `{ state, messages, importedPlcBlocks: [...] }`. In multiuser mode, attempts on a not-checked-out target surface a clean `{ "error": "NotCheckedOut", ... }` JSON with a hint.

**Subgroup-aware:** for unit imports the CLI first locates the subgroup that already holds the block (`FindContainingComposition`) and imports there, so `Override` matches it. Without this, blocks nested in subgroups (as in the LibTe library) fail with *"an object with the name 'X' already exists in the plc"* because `Override` only replaces within the target composition. Genuinely new blocks fall back to the unit/PLC root.

Dependency ordering matters: import the FB before its instance DB, and the instance DB before the caller that uses it. Otherwise the importer reports "Dependent object 'X' not found in the Project."

### `import-dir <plc> [unit] <dir>`
Imports every `.s7dcl` in `<dir>` in dependency order (UDT `TYPE` → `FUNCTION`/`FUNCTION_BLOCK` → `DATA_BLOCK`), each into the subgroup that already holds it (same subgroup-aware logic as `import-block-sd`). Sibling `.s7res` files are picked up automatically. Returns per-file `{ fileBase, placedAsNew, state, importedBlocks, messages }` plus `succeeded`/`failed` counts. New blocks (not found anywhere in scope) land at the unit/PLC root with `placedAsNew: true` — manifest-driven group recreation is not yet implemented.

### `changes <plc> <unit> [--baseline <manifest>] [--out <snapshot>]`
Diffs the unit against a baseline manifest (a prior `_manifest.json`). Cheap-probe-then-hash: if a block's four change timestamps match the baseline it's reported unchanged without re-export; only blocks whose timestamps advanced (or that are new) are exported to a temp dir and content-fingerprinted. A moved timestamp with an identical fingerprint (e.g. recompile, no real edit) counts as unchanged. Returns `summary { added, removed, modified, unchanged }` plus `added` / `removed` / `modified` lists; `modified` entries include `changed: [code|interface|structure|parameter]`. `--out` writes the current snapshot as a fresh manifest. Without `--baseline`, everything is reported as new.

### `audit <plc> [unit]`
Audits a unit (or classic scope when `unit` is omitted) against the LibTe programming guideline. Exports each block to a temp dir and scans the SD source for: `missingInfoHeader` (SCL code block with neither `© by Schuler` nor `Bausteinbeschreibung`), `authorIsVersion` (`S7_Author` holding a version number), `draftVersion` (`S7_Version` is `0.x`), `namingCase` (FC/FB name not matching `LibTe_`/`xLibTe_`/`json_`/`README_`/`@`), and `paramPrefix` (inputs not `i…`, outputs not `q…`, in/out not `iq…`). Returns `counts` per issue type and per-block `findings`.

### `export-block <plc> [unit] <block> <out.xml>` — legacy XML
Tokenized Simatic ML format. Less LLM-friendly than SD. Use only if a tool downstream requires the XML schema.

### `export-unit <plc> <unit> <outdir>` — legacy XML
### `import-block <plc> [unit] <in.xml>` — legacy XML
`ImportOptions.Override`. Same NotCheckedOut handling as the SD variant.

### `compile <plc>`
Calls `((IEngineeringServiceProvider)plcSoftware).GetService<ICompilable>().Compile()`. Returns:
```
{ "plc": "...", "state": "Success|Warning|Error",
  "errorCount": N, "warningCount": N,
  "messages": [ { state, path, description, dateTime } ] }
```
Exit code is 5 if `state == Error`, 0 otherwise. Always compile before export (TIA refuses to export inconsistent blocks) and after import (verify the change actually resolves).

### `save`
Mode-aware: `LocalSession.Save()` in multiuser, `Project.Save()` in single-user. **Never auto-commits to the multiuser server** — check-in stays a user action in the TIA GUI. Returns `{ saved: true, mode, projectPath }`.

### `probe-type <typeFullName>` — diagnostic
Dumps methods / properties / enum values of any `Siemens.Engineering.*` type using the running AssemblyResolve hook. Use to discover undocumented API surface. Example: `probe-type Siemens.Engineering.SW.Units.PlcUnit`.

### `list-hmi`
Lists all HMI devices in the open project with type (`Comfort` or `Unified`) and sub-object inventory (screens, text lists, cycles, graphic lists, etc.). Use this to discover the HMI name before calling `export-hmi`.

```json
{ "count": 1, "hmis": [ { "name": "HMI_RT_1", "type": "Comfort", "deviceItemName": "HMI_RT_1", "subObjects": { ... } } ] }
```

### `export-hmi <hmi> <outdir>`
Exports a complete Comfort HMI to a structured directory:
- `TagTables/` — one XML per tag table (Openness XML format)
- `Screens/` — one XML per screen
- `Connections/` — one XML per PLC connection
- `Scripts/` — VBScript files
- `TextLists/` — text list XMLs
- `Cycles/` — acquisition cycle definitions
- `GlobalElements/`, `ScreenOverview/`, `SlideInScreens/` — if present
- `_manifest.json` — inventory of everything exported

GraphicLists are intentionally skipped (known TIA stability issue on export).

Unified HMI: sub-objects are enumerated in the manifest but not exported to files (DirectoryInfo-based export not yet wired).

### `import-hmi <hmi> <dir>`
Re-imports a previously exported HMI from a structured directory. Iterates the `_manifest.json` and re-imports each item via its category sub-folder.

### `convert-hmi-tags <input.xml|dir> <outdir>`
Converts HMI tag table XML file(s) (as produced by `export-hmi`) to compact JSON. Does **not** require TIA Portal to be running — it is a pure file transformation.

**What is stripped** (zero information loss for reading/editing):
- `<DocumentInfo>` block listing installed products (~45 lines, identical in every file)
- All `ID="…"` hex sequence attributes
- All `CompositionName="…"` and `TargetID="@OpenLink"` structural attributes
- `<Length>` and `<Coding>` (derivable from DataType)
- `<DisplayName>` and `<TagValue>` multilingual texts (always empty in Comfort exports)
- Empty `<Text />` entries in multilingual comment items

**Connection-per-file rule:** a tag table whose tags span multiple connections is automatically split into `<Table>__<Connection>.json` + `<Table>__internal.json` (one file per connection group). Internal HMI tags with no PLC link land in the `internal` file and have no `"plc"` field.

**Table-level hoisting:** the most common `AcquisitionCycle` is hoisted to `"cycle"` at the table level; per-tag `"cycle"` is only written when it deviates. `"connection"` is always at the table level (guaranteed single connection per file). `"hmiType"` is omitted when equal to `"type"`. Multilingual comments are collapsed to a plain string when all languages agree.

**Output shape:**
```json
{
  "table": "Dsa_I",
  "connection": "HMI_Verb_Visu_PC",
  "cycle": "1 s",
  "tags": [
    { "name": "Dsa.Act.position", "plc": "Dsa.Act.position", "type": "Real" },
    { "name": "Dsa.InOut.IX_ShaftBreak[1]", "plc": "Dsa.InOut.IX_ShaftBreak[1]", "type": "Bool" }
  ]
}
```
Internal tag (no `"plc"`):
```json
{ "name": "hmi.DD.BCu.DisplaceRetractOffset", "type": "Real" }
```
Tag with differing HMI type and a multilingual comment:
```json
{ "name": "CONST_TRUE", "type": "Bool", "hmiType": "Int", "start": "1",
  "comment": { "de": "Immer True", "en": "Immer True", "es": "TRUE" } }
```

Typical result: **32 MB XML → 420 KB JSON** (99% reduction) across 87 tag table files producing 104 JSON files.

## Output and error conventions

- **stdout is always JSON.** Pipe it through `jq` / `python -c 'json.load'` safely. The only exceptions are the bundled `help` text (when no verb given) and the `BadArguments` error (still JSON, but earlier in the pipeline).
- **stderr carries human logs.** Add `--verbose` for AssemblyResolve / attach diagnostics. With `2>/dev/null` you get pure JSON on stdout.
- **Exit codes**: 0 = success · 1 = unexpected exception · 2 = bad arguments · 3 = PLC/Unit/Block not found · 4 = NotCheckedOut (multiuser) · 5 = compile/export/import reported `Failure` state.
- **Error shape**:
```
{ "error": "<ExceptionTypeOrCode>", "message": "...",
  "candidates": [ "..." ],   // for *NotFound errors — alternative names the user might have meant
  "details": "...",          // stack trace (only for unhandled exceptions)
  "hint": "..."              // human-readable next step (only on NotCheckedOut and similar)
}
```

## Recommended workflow

1. `list-processes` → confirm TIA running and a project open. If `projectPath` is null, ask the user to open it.
2. `list` once at the start → identify PLC names, units, and the language of the OB(s) you'll modify. The shape is the source of truth for resolving names; don't guess.
3. `compile <plc>` → establish a clean baseline. If errors exist that aren't yours, surface them to the user before editing.
4. (Optional) `export-block-sd` an existing similar block as a template if you're unsure of the project's pragma conventions (e.g. `S7_UnitAccess`, namespace style).
5. Author / edit `.s7dcl` files (see **simatic-sd** skill for the rules — `S7_EditorMode`, namespace wrapping, classic↔unit visibility).
6. Import in **dependency order**: FB → InstanceDB → calling block. For many files at once use `import-dir`, which sorts by dependency rank and places each block in its existing subgroup.
7. `compile <plc>` → fix any errors and re-import. Errors mentioning `_Callee` or "Access ... is not possible" are visibility issues — see simatic-sd skill.
8. `save` when compile is clean. Inform the user; in multiuser, remind them check-in is a GUI step.

**Editing an existing library (round-trip):** `export-unit-sd` to a working dir (keep the `_manifest.json` as your baseline) → edit `.s7dcl` files → `import-dir` (or per-block) → `compile` → `save`. Use `changes <plc> <unit> --baseline <dir>/_manifest.json` to see what moved, and `export-unit-sd --changed-only` to refresh only changed blocks. Run `audit` to check the unit against the LibTe guideline before/after.

## Common pitfalls

- **`projectPath: null` in `list-processes`** — TIA is running but no project is open. Ask the user to open one. Don't try `list` / `export` / `compile` first.
- **`EngineeringSecurityException ... operation has timed out`** — first-run Openness Access dialog wasn't approved. Ask the user to click "Yes, all" in TIA Portal, then retry the same command.
- **`EngineeringTargetInvocationException: Inconsistent blocks ... cannot be exported`** — run `compile <plc>` first, then re-export.
- **`Dependent object 'X' not found in the Project'` on import** — you imported the dependent (instance DB or caller) before its FB. Fix the order, or use `import-dir` which sorts by dependency rank.
- **`an object with the name 'X' already exists in the plc'` on a unit import** — the block lives in a subgroup and you're on an old build whose importer only targeted the unit root. The current `import-block-sd` / `import-dir` resolve the containing subgroup automatically; rebuild + redeploy the exe if you still see this.
- **`Access to '<ns>.<block>' or '<ns>.<fb>' is not possible'` on compile** — classic blocks can't call into software units. See simatic-sd skill (visibility model). The fix is structural, not a pragma.
- **`NotCheckedOut` error JSON in multiuser** — surface verbatim. The CLI does not auto-checkout; that's the user's call in TIA.
- **Large `list` JSON on a real multiuser project** — projects with many units and hundreds of blocks each produce JSON in the tens of KB. Pipe through `python -c 'json.load' | <filter>` or `jq` to extract just what you need; never paste the whole thing back to the user.

## Don't do these

- Don't shell out to `TiaOpenness.V20.exe` from a path other than `C:\Users\Schuler\Downloads\tia-to-picd\.claude\skills\TiaOpenness\TiaOpenness\TiaOpenness.V20.exe` unless the user explicitly asks for a different build. The repo-built one at `src\TiaOpenness\bin\...` works too, but the skill-bundled one is the contract.
- Don't dump full block listings into your reply to the user. Summarize.
- Don't paper over compile errors by skipping `save`. If compile fails, surface the JSON `messages` to the user and stop.
- Don't call `save` against a multiuser session and tell the user "done" — make clear that check-in (publishing to the multiuser server) is a separate GUI step they must perform.
