---
description: Export a TIA Portal screen via Openness, convert it to JSON, and build a PictureDesigner MFA page.
argument-hint: "<screen name or search>" [device-prefix]
allowed-tools: Bash, Read, Write, Edit, Glob, Skill
---
Run the full **TIA → PictureDesigner MFA** conversion for the screen matching: **$1**
Optional SC.Tags2 device-id prefix for the tags: **$2**

Use the **picturedesigner-xaml** skill for all page-building rules. Carry out every step:

## Output location (mandatory)
**Every file generated for this screen** (JSON, `.xaml`, `0x0407_de-DE_…xml`, `SC.Tags2…Config.xml`, any per-screen helper) MUST be written into a single folder named after the screen, inside the repo:
`C:\Users\Schuler\Downloads\tia-to-picd\<ScreenName>\`
Create it if missing (`mkdir -p`). Do not leave generated files loose in `C:\Users\Schuler\Downloads\`. The `<ScreenName>` is the exported screen's name without the `_MFA` suffix (e.g. `3090_Diag_Partcounter`). The raw TIA XML export under `...\export\` is the one exception — it stays where `tia_export_one.py` puts it.

## 1. Export the screen XML (from the running TIA Portal V20 — it must be open)
```
py -3.14 "C:\Users\Schuler\Downloads\tia-to-picd\scripts\tia_export_one.py" "$1" "C:\Users\Schuler\Downloads\export"
```
The script attaches via Openness, matches screens whose name contains "$1", and prints
`EXPORTED: <name> -> <path>`. Capture that XML path.
- If it prints **multiple** matches, stop and list them so the user can pick.
- If it prints **none**, stop and show the available screens it listed.
- If it errors with an import/attach problem, report it (TIA not open, library/Python issue).

## 2. Convert the XML to JSON
```
python "C:\Users\Schuler\Downloads\tia-to-picd\scripts\tia_extract.py" "<captured xml path>" -o "C:\Users\Schuler\Downloads\tia-to-picd\<ScreenName>\<ScreenName>.json" --visible-only --skip-decor
```

## 3. Read the JSON and build the MFA page (picturedesigner-xaml skill)
- Standard page (1792×792), one-space indent, fixed root namespaces, single UTF-8 BOM.
- Page name `<ScreenName>_MFA`; labels as **TextRes** + the companion
  `0x0407_de-DE_SC.PicD.<ScreenName>_MFA.xml` (file name = the dotted category, verbatim); **Color tokens** only (no hex/WPF colours).
- Control mapping: TextField→TextBlockControl; input IOField→ValueBoxUserLock; output IOField→
  ValueBlockSimple; Bit_Vorwahl faceplate→CheckBoxUserLock; status→VerticalLED (bind **State**);
  Bar→GaugeSimple/BarGraphSimple; command Buttons / product-data faceplates→**ButtonUserLock +
  `Command="{Binding SetTagCommand}"` + `CommandParameter="tag@value"`** (NOT MFA UcFunctionButton
  unless it's a genuine MFA machine-function selector — those need SC.Mfa.<comp>.Config at runtime).
- Add a bottom **MFA command-button bar** for the screen's buttons (Online/Offline/Übernehmen/
  Rückgängig/Hilfe, etc.).
- For **repetitive tables** (cam tables, parameter-row screens) generate the XAML with a small
  Python loop (like `gen_1080_mfa.py`) instead of hand-writing every control.
- **Tags:** strip TIA's wrapping double-quotes; keep the dotted path. **Device-prefix every
  PicDTagBinding** with **$2** (default `X1_PLC`) → `$2.hmi.DD.…`, so SC.Tags2 can resolve them.

## 3b. Generate the SC.Tags2 tag map (always)
```
python "C:\Users\Schuler\Downloads\tia-to-picd\scripts\gen_tags_config.py" "<page>.xaml" --device $2
```
→ `SC.Tags2.Tags.<Page>.Config.xml` (one `<Tag Id>` → OPC UA nodeid per bound tag). This connects
the controls to PLC variables. See `references/tags-config.md`; the nodeids are best-effort and
should be verified against the PLC (or resolved via Openness).

## 4. Finish
- Stamp exactly one UTF-8 BOM on both files (`C:\Users\Schuler\Downloads\tia-to-picd\scripts\stamp_bom.py`),
  then run `C:\Users\Schuler\Downloads\tia-to-picd\scripts\validate.py <page>.xaml` and fix every ERROR (WARNINGs/NOTES are advisory).

## 5. Present
The three files (`.xaml`, `0x0407_de-DE_SC.PicD.<Page>.xml`, `SC.Tags2.Tags.<Page>.Config.xml`) —
all inside `tia-to-picd\<ScreenName>\` — the page name/canvas and the device id used, what you
mapped/omitted (and why), and the reminder to import the de-DE text file AND the tags config (and
verify the nodeids) on the project side.
