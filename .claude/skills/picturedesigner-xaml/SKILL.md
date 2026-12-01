---
name: picturedesigner-xaml
description: Generate valid Schuler PictureDesigner HMI page XAML (.xaml UserControl files for the SPACE project) from a plain-language description of the screen, OR by converting a Siemens TIA Portal HMI screen export into a PictureDesigner page. Use this skill whenever the user describes an HMI page, screen, faceplate, dialog, status screen, or sub-page and wants the corresponding XAML — including when they mention PictureDesigner, PicD, SPACE, SPS/PLC tag bindings, PicDTagBinding, PicDPDat, TextRes, ValueBlock, Gauge, VerticalLED, MFA function buttons, safety or hydraulic elements, or ask to "lay out", "place", or "bind" controls on a Canvas; and whenever they want to convert/recreate a TIA Portal screen export (Hmi.Screen.Screen XML, e.g. a numbered screen like 1020.xml) as a PictureDesigner page. Also use when editing or extending an existing PictureDesigner .xaml file, or generating the matching de-DE text-resource file. Do NOT use for generic WPF/UWP/Avalonia XAML unrelated to PictureDesigner.
---

# PictureDesigner HMI XAML

Generate XAML pages for the Schuler **PictureDesigner** HMI editor (`SC.*` control library, SPACE project). The output must load in PictureDesigner without errors **and resolve at runtime**, so structure, namespaces, control names, attribute order, binding syntax, tag prefixes and encoding must match the editor's own export exactly — this is **not** generic WPF XAML.

The bundled `references/PictureDesigner_XAML_Format.pdf` is the authoritative spec and `references/HmiElementConfig.xml` the authoritative tag-mapping config; the markdown references distill both for direct use. When something is unclear or unusual, consult the PDF.

## Two entry points

1. **From a description** (natural language) — follow the Workflow below.
2. **From a TIA Portal screen export** — the user gives a `<Hmi.Screen.Screen>` XML (a Siemens TIA/WinCC screen, often a numbered file like `1020.xml`) and wants the PicD equivalent. **Don't hand-read the whole file** — run `scripts/tia_extract.py` to get a clean JSON inventory, then build from it. Full procedure in `references/tia-conversion.md`. The Page skeleton, control shape, bindings, encoding and validation below all still apply.

## Workflow

1. **Read the description** (or the extracted JSON). Pull out: page name, PictureType (full page? dialog? status screen?), the controls, their layout, the labels, and the data bindings (PLC tags, product data, variables).
2. **Pick the PictureType** → it fixes the canvas size and outer container. Default **Standard** (1792×792, `BorderSimple`). See `references/picture-types.md` for the full table and the dialog / BigView / ActVal special cases.
3. **Pick the page name** → drives the file name and the `TextRes` `Category` (`SC.PicD.<PageNameWithoutExtension>`). Use the user's name or derive a sensible one and say so.
4. **Lay out the controls.** Absolute `Canvas.Left/Top`; favour an 8 px grid but it isn't enforced. Default sizes, row pitch and column positions are in `references/layout.md`. When converting, re-lay-out in PicD style — don't pixel-copy TIA coordinates (different canvas size).
5. **Emit each control** in the exact tag shape and attribute order (below; full catalog in `references/controls.md`). Mind the property-name traps (`VerticalLED.State`, `AngularPosition.Angle`, combo `SelectedValue`, `UcMfaButtons` `InitForPicD="true"`).
6. **Add bindings** with the exact syntax in `references/bindings.md`. **Every `PicDTagBinding` path must start with a configured device-id prefix** (HMI connection, e.g. `X0_PLC.…`) or the component placeholder `#.…`, or it is `NameUnresolved` at runtime — see **Runtime resolution** below. For genuinely unknown tags insert the XML-safe marker `X1_PLC.TODO_Struktur.TODO_Signal` (never `<…>` angle brackets) and list every placeholder afterwards.
7. **Always generate the two companion files.** (a) The German text file `0x0407_de-DE_SC.PicD.<Page>.xml` (one `<Text>` per `TextRes` key) per `references/text-resources.md`, so the labels resolve. (b) The **SC.Tags2 tags config** `SC.Tags2.Tags.<Page>.Config.xml` (one `<Tag>` per distinct bound tag → OPC UA nodeid, under the device) per `references/tags-config.md` — this is what connects the controls to PLC variables. Use `scripts/gen_tags_config.py <page>.xaml --device <Device>`.
8. **Filter the file** Use TiaOpenness Skill to filter the Json file.
9. **Write the file** with the header + **exactly one UTF-8 BOM** (see Encoding), then **validate** with `scripts/validate.py` and fix every ERROR.
10. **Present** the three files — the `.xaml`, the companion `0x0407_de-DE_SC.PicD.<Page>.xml`, and `SC.Tags2.Tags.<Page>.Config.xml` — plus a short note: page name, PictureType/canvas, the device id used, inserted tag placeholders, **the reminder to import the text + tags configs**, PicDPDat form used, and assumptions/omissions.

Labels are emitted as `TextRes` (localizable), never literal `Text="…"`, unless the user says to hardcode a string. (If the project's text service isn't set up and the user just wants it readable now, offer to hardcode the German text — labels otherwise render as `#Category:Key#` at runtime.)

## Runtime resolution — a valid page that shows nothing usually fails one of these

The editor loading the file is **not** the same as the deployed page working. Three things bite after a clean import:

- **Tag device-id prefix (mandatory).** SC.Tags2 resolves a tag by its **first path segment = device id**. A path like `hmi.DD.Slide.posTdc` or `Slide.Act.force` (a TIA namespace / bare DB name) is `NameUnresolved` — *"device id 'hmi' is not included in sc.tags2 configuration"*. Prefix with a **configured device id** (the HMI connection name, e.g. `X0_PLC.…`) or `#.…`. To get the real prefix and the exact UDT sub-fields, use the **`my-server` MCP** (`list_devices`, `list_hmi_connections`, `resolve_binding`, `get_plc_tags`, `get_hmi_element_tags`); if it's unavailable, ask the user for the connection/device-id prefix. Then emit the matching `SC.Tags2.Tags.<Page>.Config.xml` (`references/tags-config.md`, via `scripts/gen_tags_config.py`) so the prefixed tags resolve to real PLC nodeids.
- **TextRes import.** `TextRes` labels render as the literal placeholder `#SC.PicD.<Page>:Key#` until the companion `0x0407_de-DE_SC.PicD.<Page>.xml` is **imported into the project's text service and redeployed**. `BindingFallbackValue` only shows in the editor, not the deployed runtime. Always hand over the text file and say it must be imported.
- **MFA config.** `UcFunctionButton` / `UcMfaButtons` / `UcModeButton` / `UcOptionButton` resolve against a runtime `SC.Mfa.<Component>.Config` (component from the toolbar, e.g. `M1`). Without it they render **"SC.Mfa.<comp>.Config is missing"**. Only use MFA controls for genuine MFA machine-function selectors; for ordinary command buttons use `ButtonUserLock` + `SetTagCommand`.

`scripts/validate.py` prints these as NOTES so they aren't forgotten.

## Page skeleton (Standard PictureType)

Indentation is **one space per level** (matching the editor). The default XAML namespace is written **last** on the `UserControl`.

```xml
<?xml version="1.0" encoding="utf-8"?>
<!-- Created with PictureDesigner 1.0.3.172-->
<!-- <DD.MM.YYYY HH:MM:SS> -->
<!-- <MACHINE/user> -->
<UserControl xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml" xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:d="http://schemas.microsoft.com/expression/blend/2008" xmlns:ui="http://schemas.modernwpf.com/2019" xmlns:sys="clr-namespace:System;assembly=mscorlib" xmlns:converter="clr-namespace:SC.Lib.Gui.Wpf.Converter;assembly=SC.Lib.Gui.Wpf" xmlns:style="clr-namespace:SC.Lib.Gui.Wpf.Style;assembly=SC.Lib.Gui.Wpf" mc:Ignorable="d" d:DesignHeight="500" d:DesignWidth="1000" xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation">
 <UserControl.Resources />
 <BorderSimple Fill="Color_L">
  <Canvas Width="1792" Height="792">
   <!-- controls go here, one per line -->
  </Canvas>
 </BorderSimple>
</UserControl>
```

- The root namespace block is **fixed** — copy it verbatim, every attribute, in this order, default namespace last.
- For dialogs, BigView, ActValScreen etc. the header attribute, container and resources differ — follow `references/picture-types.md`.
- Replace `<UserControl.Resources />` with a populated block when the page declares variables or a scale factor.
- The comment header is conventional metadata: default version `1.0.3.172`, current date/time, a generic origin like `SRV-HMI/skill`. Don't invent a real user name. (The editor bumps the version, rewrites the date and stamps the real machine/user on its next save — expected.)

## Control element shape & attribute order

The prefix equals the control's **TechnicalName**; the `xmlns:` is declared **inline on the element**:

```xml
<TechnicalName:TechnicalName x:Name="…" Canvas.Left="…" Canvas.Top="…" Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="…" Height="…" …control-specific… xmlns:TechnicalName="clr-namespace:…;assembly=…" />
```

Order: `x:Name` → `Canvas.Left` → `Canvas.Top` → `Panel.ZIndex="1"` → `Visibility="Visible"` → `IsHitTestVisible="False"` (non-clickable only) → `Width` → `Height` → control-specific → inline `xmlns:`. `Panel.ZIndex="1"` and `Visibility` are written on essentially every control. Controls with children (ContentControl, ComboBox, ImageList, TabControl) are not self-closing — see `references/controls.md`.

Use **Color tokens** for `Fill`/`Stroke` (`Color_L`, `Color_P`, `Color_F`, …), never WPF colour names or hex, and don't put inline WPF font properties on `SC.*` controls — both load wrong / are dropped.

## Bindings (quick map — detail in references/bindings.md)

- `{PicDTagBinding <deviceId>.<path>,FromHMI=…,FallbackValue=…,UpdateSourceEvent=Actuated,InvertBool=true}` — PLC tag. The path **must** be device-qualified (`X0_PLC.…`) or `#.…`; arrays `[n]`; `.ToHMI.`/`.FromHMI.`; sub-fields per `references/hmi-element-mapping.md`. Strip any wrapping `"` from TIA names (a literal `"` breaks the attribute).
- `{TextRes  Key=…, Category=SC.PicD.<Page>, BindingFallbackValue=… }` — localized text (two spaces after `TextRes`).
- `{PicDPDat <path>,FallbackValue=}` / `…,Property=…,…` — product data, on `DataContext`.
- `{PicDVariableBinding …}` / `{PicDLocalVariableBinding …}` — variables.
- `Command="{Binding SetTagCommand}"` + literal `CommandParameter="Tag@Value"` — command buttons (`ButtonUserLock`/`ButtonInvisible`).
- Multi-tag bool → `BoolExpression` sub-node (not an attribute).

> Comma spacing: emit PicD extensions without spaces after commas, but note the **live editor itself writes a space after the first comma** (`{PicDTagBinding tag, FromHMI=…}`) on re-save — both forms load, so don't "fix" the editor's output and don't treat it as an error.

## Encoding — exactly one UTF-8 BOM

PictureDesigner files are **UTF-8 with a single BOM**. The naive re-stamp is a trap: reading with the plain `utf-8` codec keeps an existing BOM as a character, and writing `utf-8-sig` then prepends a **second** one. A double BOM (`ef bb bf ef bb bf`) makes PicD's import throw *"Ungültige Daten auf Stammebene. Zeile 1, Position 1."* Use `scripts/stamp_bom.py` (or the snippet below), and verify bytes `[3:6]` too — checking only the first 3 bytes passes even with a double BOM.

```python
raw = open(path, "rb").read()
while raw.startswith(b"\xef\xbb\xbf"): raw = raw[3:]   # strip ALL leading BOMs
open(path, "w", encoding="utf-8-sig").write(raw.decode("utf-8").lstrip("﻿"))  # write one
```

## Validate before presenting

```bash
python scripts/validate.py <file.xaml>
```
Checks: single UTF-8 BOM (double BOM = ERROR); well-formed XML; root + container/Canvas frame; fixed root namespaces; inline `xmlns:` per control; attribute presence (`Visibility`); property-name traps; grid alignment; `hmi.`-prefixed (unresolvable) tags. It also prints runtime **NOTES** (device-id prefix, TextRes import, MFA config). **Fix every ERROR.** WARNINGs are advisory (off-grid coordinates, empty fallbacks) — the editor itself emits some, so use judgment.

## Reference files

- `references/tia-conversion.md` — converting a TIA Portal `Hmi.Screen.Screen` export into a PicD page: extractor usage, element→control mapping, tag prefixing, what to drop.
- `references/picture-types.md` — the 12 PictureTypes: canvas sizes, containers, dialog/BigView/ActVal rules.
- `references/controls.md` — full control catalog by library, attribute order, property traps, container sub-nodes, VariableInitializer.
- `references/bindings.md` — every markup extension, tag-path conventions, escaping, Command/BoolExpression/TextCategory.
- `references/hmi-element-mapping.md` — which tag sub-field each control property needs per PLC HMIElement UDT (from HmiElementConfig.xml).
- `references/text-resources.md` — the companion `0x0407_de-DE_SC.PicD.<Page>.xml` text file format.
- `references/tags-config.md` — the companion `SC.Tags2.Tags.<Page>.Config.xml` (Tag Id → OPC UA nodeid) that connects the bindings to PLC variables.
- `references/layout.md` — canvas grid, default control sizes, column/row conventions.
- `references/PictureDesigner_XAML_Format.pdf` — authoritative spec. `references/HmiElementConfig.xml` — authoritative tag mapping. `references/examples/` — real de-DE text files.

## Scripts

- `scripts/validate.py <file.xaml>` — structure/namespace/encoding/binding validation + runtime notes.
- `scripts/stamp_bom.py <file>` — force exactly one UTF-8 BOM (idempotent).
- `scripts/tia_extract.py <screen>.xml -o out.json [--visible-only] [--skip-decor]` — clean JSON inventory of a TIA Portal screen export.
- `scripts/gen_tags_config.py <page>.xaml --device <Device>` — SC.Tags2 tags config (Tag Id → OPC UA nodeid) from a page's bindings.

## Live project introspection (MCP)

When a `my-server` (TIA Openness) MCP is connected, prefer it over guessing tag paths: `list_devices`, `list_hmi_connections(hmi)` (the real binding prefix), `list_tag_tables`, `get_plc_tags`, `get_hmi_element_tags`, `resolve_binding(plc, tag)` (data type + UDT member paths), `list_udts`/`get_udt_members`. If `attach` fails (e.g. TIA scripting not installed), fall back to asking the user for the device-id prefix.
