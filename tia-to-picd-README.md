# TIA Portal → PictureDesigner MFA — conversion kit

Turn a **Siemens TIA Portal HMI screen** into a **Schuler PictureDesigner MFA page**, driven
conversationally from Claude Code. Self-contained: skill + scripts + command + templates + examples.

**Pipeline:** TIA screen → export XML (Openness) → clean JSON → **three files**:
`<Page>.xaml` + `0x0407_de-DE_SC.PicD.<Page>.xml` (German text) + `SC.Tags2.Tags.<Page>.Config.xml`
(tag map). → validate.

---

## Ablauf auf Deutsch (Kurzfassung)

Damit auch ohne Claude-Code-Erfahrung nachvollziehbar ist, was hier passiert:

1. **Export** — TIA Portal V20 ist geöffnet, `scripts/tia_export_one.py` verbindet sich per
   **Openness** mit dem laufenden Projekt und exportiert den gesuchten Screen (Namens-Teilstring)
   als rohe SimaticML-XML.
2. **JSON-Extraktion** — `scripts/tia_extract.py` liest diese XML und erzeugt eine kompakte,
   lesbare **JSON**-Inventarliste aller sichtbaren Controls (Texte, IOFields, Buttons, Faceplates …).
3. **Seiten-Aufbau** — anhand der JSON und der Regeln im Skill **picturedesigner-xaml**
   (`.claude/skills/picturedesigner-xaml/SKILL.md` + `references/`) wird die eigentliche
   PictureDesigner-Seite als `.xaml` neu aufgebaut (nicht 1:1 kopiert, sondern im PicD-Stil neu
   layoutet, siehe [CONVENTIONS.md](CONVENTIONS.md)). Bei sich wiederholenden Tabellen (Nockenbahnen,
   Parameterlisten) wird die XAML per Python-Schleife generiert statt Control für Control von Hand.
4. **Texte** — alle Labels werden als `TextRes` ausgelagert; parallel entsteht die deutsche
   Text-Ressourcendatei `0x0407_de-DE_SC.PicD.<Seite>.xml`.
5. **Tag-Zuordnung** — `scripts/gen_tags_config.py` erzeugt `SC.Tags2.Tags.<Seite>.Config.xml`:
   jede Bindung bekommt eine OPC-UA-Nodeid unter dem angegebenen Geräte-Präfix (Default `X1_PLC`).
   Ohne diese Datei laufen die Controls leer (`NameUnresolved`).
6. **Validierung** — `scripts/validate.py` prüft Struktur, Namespaces, BOM, Komma-Quoting und
   Geräte-Präfix; alle ERRORs müssen vor der Übergabe behoben sein.
7. **Ablage** — jeder konvertierte Screen bekommt einen eigenen Ordner
   `tia-to-picd\<ScreenName>\` mit allen drei Ausgabedateien plus dem eventuell verwendeten
   Generator-Script (siehe z. B. `4110_Para_IText_Valve_Control_1\` oder
   `4150_Para_ImportExport\`). Nur der rohe TIA-Export bleibt außerhalb, unter `export\` bzw. hier
   z. B. in `4 Service\` (Sammel-Export mehrerer Screens auf einmal).
8. **Import ins Projekt** (manuell, nicht automatisiert) — die de-DE-Textdatei über den Text-Dienst
   und die Tags-Config über SC.Tags2 importieren, Nodeids gegen die SPS verifizieren, neu ausrollen.

Ausgeführt wird der ganze Ablauf mit einem Befehl in Claude Code, z. B.:
```
/convert-screen "4040 Parameter Common" X1_PLC
```
`"…"` = Screenname (Teilstring-Suche), `X1_PLC` = SC.Tags2-Geräte-Id für den Tag-Präfix. Auch normale
Sprache funktioniert (*"konvertiere Screen 4040 zu einer MFA-Seite"*).

**Alternativer Massen-Export:** statt einzelner Screens lassen sich über den MCP-Server
`my-server` (`list_hmis`, `list_screens`, `export_screen`, `export_all_screens`) auch alle Screens
eines HMI-Geräts auf einmal exportieren — Ergebnis landet in `export_all/` (roh) bzw.
`export_all_json/` (konvertiert), siehe die Ordnerstruktur dort. Der `export_all_screens`-Aufruf
kann im Tool selbst als "timed out" erscheinen, der Export läuft server-seitig aber weiter — in dem
Fall den Ziel-Ordner pollen statt den Export neu zu starten.

---

## Run it (conversational)

With TIA Portal V20 open on the project, in Claude Code:
```
/convert-screen "4040 Parameter Common" X1_PLC
```
`"…"` = screen name (substring match). `X1_PLC` = SC.Tags2 device id used to prefix the tags.
Plain English (*"convert screen 4040 to an MFA"*) triggers the same steps.

## Components

| Component | Type | Path | Role |
|---|---|---|---|
| **picturedesigner-xaml** | **Claude Code Skill** | `.claude/skills/picturedesigner-xaml/` | Page-building rules: `SKILL.md` + `references/` (controls, bindings, layout, picture-types, text-resources, **tags-config**, hmi-element-mapping, tia-conversion, `HmiElementConfig.xml`, the spec PDF, examples) + `scripts/`. Editable here; active as a project skill when this folder is the working dir. |
| **TiaOpenness** | Claude Code Skill (optional) | `.claude/skills/TiaOpenness/TiaOpenness/` | Broader Openness bridge (CLI + optional MCP server) for inspecting/exporting/importing PLC blocks and HMI devices beyond single-screen conversion. Not required for the core pipeline. |
| **convert-screen** | **Slash command** | `.claude/commands/convert-screen.md` | The conversational entry point — orchestrates export→JSON→build→tags→validate, and enforces the per-screen output folder. |
| `scripts/tia_export_one.py` | Python script | exports one matching screen from the running TIA Portal via **Openness** → SimaticML XML |
| `scripts/tia_extract.py` | Python script | the verbose TIA XML → clean **JSON** inventory |
| `scripts/gen_tags_config.py` | Python script | a page's bindings → **`SC.Tags2.Tags.<Page>.Config.xml`** (Tag Id → OPC UA nodeid) |
| `scripts/validate.py` | Python script | validate the `.xaml` (structure, namespaces, single BOM, comma-quoting, device-prefix) + runtime NOTES |
| `scripts/stamp_bom.py` | Python script | force exactly one UTF-8 BOM |
| `templates/gen_1080_mfa.py` | Python template | **cam-table** generator pattern (16 rows × columns) |
| `templates/gen_4040_mfa.py` | Python template | **parameter-grid** generator pattern (sections × Max/Min columns) |
| **`my-server` MCP** (`list_hmis`, `list_screens`, `export_screen`, `export_all_screens`, `attach`/`detach`/`status`) | MCP server | bulk export of **all** screens of an HMI device at once, instead of one-by-one via `tia_export_one.py` — output under `export_all/` and `export_all_json/` |
| `examples/` | sample output | complete 3-file sets for **1080** (cam table) and **4040** (parameter grid) |
| **CONVENTIONS.md** | doc | the hard-won rules (read this) |
| **siemens_tia_scripting** | dependency (pip, Py 3.12–3.14) | the Siemens lib that talks to Openness — installed, not in folder |
| **TIA Portal V20 + Openness** | dependency (running app) | the live project the export reads |

## The three output files (per page)
- **`<Page>.xaml`** — Standard page (1792×792). Labels are `TextRes`; bindings are device-prefixed.
- **`0x0407_de-DE_SC.PicD.<Page>.xml`** — German text; file name = the dotted category, verbatim.
- **`SC.Tags2.Tags.<Page>.Config.xml`** — `<Tag Id>`→nodeid under the device; this is what makes the
  controls actually read/write PLC variables.

**Output location:** every file generated for a screen (JSON, `.xaml`, the de-DE text file, the
tags config, and any per-screen generator script) is written into one folder named after the
screen: `tia-to-picd\<ScreenName>\` — e.g. [4110_Para_IText_Valve_Control_1](4110_Para_IText_Valve_Control_1)
or [4150_Para_ImportExport](4150_Para_ImportExport). The only exception is the raw TIA XML export,
which stays under `export\` (single-screen) or a folder like [4 Service](4 Service) (bulk export).

## Prerequisites (one-time)
1. **Python 3.12 / 3.13 / 3.14** with `siemens_tia_scripting` (wheel from Siemens Entry 109742322,
   `py -3.14 -m pip install …-cp314-…whl`) and `mcp` (only if you also use the optional MCP server).
2. **TIA Portal V15.1+ (V20 here)** with Openness; your user in the *Siemens TIA Openness* group;
   accept the Openness security dialog on first connect.
3. The **picturedesigner-xaml** skill active (run Claude Code from this folder, or copy the skill to
   `~\.claude\skills\`).

## Conventions
See **[CONVENTIONS.md](CONVENTIONS.md)** — the rules the skill/scripts enforce (single BOM; text-file
name = dotted category; single-quote comma/`}` values; mandatory device prefix + tag map; `ButtonUserLock`
not MFA controls for commands; Color tokens; re-layout don't pixel-copy; tables via generator loop).

## Project-side steps (not automated)
- **Device id:** default `X1_PLC`; pass the real connection id if different. It must exist in the
  project's `SC.Tags2.Devices.*.Config.xml`.
- **Verify nodeids** in the tags config against the PLC (they're best-effort) or resolve via Openness.
- **Import** the de-DE text file (text service) and the tags config (SC.Tags2), then redeploy.

## Examples / converted screens so far
- `examples/1080_Auto_Cams_MFA.*` — cam-table screen, complete 3-file set.
- `examples/4040_Parameter_Common_MFA.*` — parameter-grid screen, complete 3-file set.
- `examples/3150_Diag_Valve_Contr_1_MFA.*` — **partial** (xaml + de only, no tags config; not built by
  this pipeline). Re-run `/convert-screen "3150…"` to complete it, or remove it.
- [4110_Para_IText_Valve_Control_1](4110_Para_IText_Valve_Control_1) — parameter/valve-control
  screen, complete 3-file set + its own generator script.
- [4150_Para_ImportExport](4150_Para_ImportExport) — import/export parameter screen, complete
  3-file set + its own generator script.

## Not included (deliberately)
- The project-level `SC.Tags2.Devices.*` connection config and `HMIElementConfig.xml` live in the
  project (the latter is mirrored read-only under the skill's `references/`).
- Raw XML/JSON dumps and the Openness PDF — reference only, not needed to run the process.
