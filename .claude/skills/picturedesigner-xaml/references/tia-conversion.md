# Converting a TIA Portal screen export -> PictureDesigner page

A common real task: the user hands you a **Siemens TIA Portal HMI screen export** (a big
`<Hmi.Screen.Screen>` XML, often 100s of KB) and wants the equivalent **PictureDesigner**
page. This is a *re-implementation*, not a format conversion - TIA WinCC and PicD are
different runtimes. Recreate the screen's data and intent with PicD controls; don't try to
preserve TIA internals (faceplates, VBScripts, animations, layers).

## Step 0 - recognise the input

A TIA export's root is `<Document>` with `<Hmi.Screen.Screen ID="0">` inside (attributes
`Name`, `Number`, `Width`, `Height`). It is **not** a PicD `<UserControl>`. If you see this,
follow this guide.

## Step 1 - extract a clean inventory (don't hand-read the whole file)

Run the bundled extractor instead of reading 12k lines into context:

```bash
python scripts/tia_extract.py <screen>.xml -o <screen>.json --visible-only --skip-decor
```

It emits compact JSON: screen size, layers (with item counts), and one record per **visible
screen item** - `kind, name, x/y/w/h, mode, format, text{de,en,es}, tags{property:tag},
min/max, faceplate, events, font`. `--visible-only` drops layers with `Visible/VisibleES=false`
(fade-out overlays, hidden userlevel buttons); `--skip-decor` drops Line/Circle/Polyline/etc.
Then `Read` the JSON and build from it - it is the source of truth, and using it catches
source quirks (e.g. a German label whose English text in the export is wrong).

## Step 2 - clarify scope and tags (ask once, up front)

Two decisions change the whole output - ask via AskUserQuestion before building:
- **Scope:** full page recreation / core parameters only / a specific area. A TIA screen often
  has decorative kinematic diagrams (lines+circles), tiny indicator lamps and product-data
  toolbars that don't map cleanly - say what you drop and why.
- **Tag handling:** the extractor keeps TIA names verbatim (quotes stripped). Confirm whether
  to keep them, rebase on the component placeholder `#.…`, or use TODO placeholders. **Either
  way they still need a device-id prefix to resolve at runtime** - see "Tags" below.

## Step 3 - map TIA elements to PicD controls

| TIA `Hmi.Screen.*` | PicD control | Notes |
|---|---|---|
| `TextField` (static) | `TextBlockControl` (`Text` = TextRes) | labels, units, headings |
| `IOField` Output | `ValueBlockSimple` | read-only numeric (`IsHitTestVisible="False"`) |
| `IOField` Input/InputOutput | `ValueBoxUserLock` | `Value="{PicDTagBinding t,FromHMI=t,FallbackValue=0,UpdateSourceEvent=Actuated}"` |
| `IOField` (string) | `TextBlockControl` / `TextBoxUserLock` | |
| `Bar` | `BarGraphSimple` (vertical) or `GaugeSimple` | PicD has no horizontal bar; pick one and say so |
| `GraphicIOField` (status lamp) | `VerticalLED` / small `ImageListSimple` | only if it carries a bool/index; tiny cam lamps are usually droppable |
| `Button` (command) | `ButtonUserLock` + `SetTagCommand` | see "Buttons" - NOT MFA controls |
| `FaceplateInstance` (Bit_Vorwahl toggle) | `CheckBoxUserLock` | `IsChecked="{PicDTagBinding bit,FromHMI=bit}"` |
| `FaceplateInstance` (product-data button) | `ButtonUserLock` + `SetTagCommand` | online/offline/takeover/undo |
| `Line/Circle/Polyline/Rectangle` (decor) | usually **drop** | kinematic schematics don't map; note the omission |
| `GraphicView` (image) | `ImageSimple` or drop | only if the bitmap exists in the PicD project |

Lay the result out with PicD conventions (`references/layout.md`), don't pixel-copy the TIA
coordinates - the TIA canvas (often 1920x920) differs from PicD Standard (1792x792).

## Tags - the #1 reason a valid page shows no data

The extractor's tag names are TIA-namespace names with the wrapping `"` stripped, e.g.
`hmi.DD.Slide.posTdc`, `Slide.Act.force`, `PARAM.Slide.ForceRatingZyl_1`. **As-is they do not
resolve at runtime.** SC.Tags2 resolves a tag by its **first path segment = device id**, and
TIA namespaces (`hmi`, a DB name like `Slide`, `PARAM`) are not configured devices. The log is:

> `tag is not resolvable in sc.tags2 service. device id 'hmi' is not included in sc.tags2 configuration`

So every `PicDTagBinding` path must start with a **configured device id** - the HMI connection
name (e.g. `X0_PLC.hmi.DD.Slide.posTdc`) or the component placeholder `#.…`. You generally
don't know the prefix from the export. Get it from one of:
- the **`my-server` MCP** tools: `list_devices`, `list_hmi_connections(hmi_name)` returns the
  exact connection prefix, `resolve_binding(plc, tag)` returns the data type + UDT member paths
  so you also pick the correct sub-field (`.Value`, `.ToHMI.…`) per `hmi-element-mapping.md`;
- otherwise **ask the user** for the connection/device-id prefix and apply it to all tags.

Also strip TIA's wrapping double-quotes: `"Slide.Act".force` -> `Slide.Act.force`. A literal `"`
inside a XAML attribute breaks the file (well-formedness). Keep the dotted path verbatim.

## Buttons - command buttons, not MFA function buttons

TIA command buttons (`IncreaseTag`, `DecreaseTag`, `ShowPopupScreen`, `SetTag`,
product-data online/offline) are **plain commands**. Map them to `ButtonUserLock` with
`Command="{Binding SetTagCommand}"` + a literal `CommandParameter="tag@value"`. Do **not** use
`UcFunctionButton`/`UcMfaButtons` unless the screen is a genuine MFA machine-function selector -
MFA controls resolve against a runtime `SC.Mfa.<Component>.Config` and render
"SC.Mfa.<comp>.Config is missing" without it. Limits to call out:
- `SetTagCommand` sets a fixed value; it can't replicate TIA `IncreaseTag`/`DecreaseTag` (+/-1).
  Wire the original request bit and note that the increment needs PLC/script handling.
- `ShowPopupScreen` is navigation, not a tag-set - leave the button command unset and document
  that it needs the project's screen-open mechanism.

## Step 4 - finish like any page

Emit TextRes labels + the companion `0x0407_de-DE_SC.PicD.<Page>.xml` (the extractor's `text.de`
gives the German values) **and** the `SC.Tags2.Tags.<Page>.Config.xml` tag map
(`scripts/gen_tags_config.py <page>.xaml --device <Device>`, see `tags-config.md`) — device-prefix
the bindings so they resolve. Stamp **one** UTF-8 BOM (`scripts/stamp_bom.py`), validate
(`scripts/validate.py`), and present with the explicit list of what you dropped, which tags need a
device-id prefix, and which button actions are approximate.
