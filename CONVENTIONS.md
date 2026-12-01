# PictureDesigner conversion — hard-won rules

The non-obvious rules this kit encodes. Each was a real failure once; the skill + scripts now
enforce them. (Full detail lives in `.claude/skills/picturedesigner-xaml/references/`.)

## Output — every page is THREE files
1. `<Page>.xaml` — the page.
2. `0x0407_de-DE_SC.PicD.<Page>.xml` — German text resources.
3. `SC.Tags2.Tags.<Page>.Config.xml` — the tag map (connects bindings to PLC variables).
All three must be delivered and imported, or the page loads but shows nothing / placeholders.

## Encoding
- **Exactly one UTF-8 BOM.** A *double* BOM (`ef bb bf ef bb bf`) makes import throw
  *"Ungültige Daten auf Stammebene. Zeile 1, Position 1."* Re-stamp with `stamp_bom.py`
  (decode utf-8-sig before writing utf-8-sig; check bytes `[3:6]`, not just `[0:3]`).

## TextRes / labels
- **File name = the dotted `<Category>` verbatim:** `0x0407_de-DE_SC.PicD.<Page>.xml`.
  Never convert the `SC.PicD.` dots to underscores (ambiguous once the page name has underscores).
  Category, the file name, and every `TextRes Category=` are the **same string**.
- **A value with a comma (or `}`) must be single-quoted:** `BindingFallbackValue='Grenzen Öltemp., -stand'`.
  An unquoted comma is a markup-extension argument separator → *"Unerwartetes Token … MarkupExtension"*.
- Labels are `TextRes` (localizable). `BindingFallbackValue` shows **only in the editor** — at
  runtime an unloaded key renders as the literal `#SC.PicD.<Page>:Key#` until the text file is
  imported + redeployed. Offer to hardcode only if the user opts out of localization.

## Tags (the device prefix is the whole game)
- SC.Tags2 resolves a tag by its **first path segment = device id**. So bindings must be
  **device-prefixed**: `PicDTagBinding X1_PLC.<TagId>` (or `#.…` for the current component). A bare
  TIA name (`hmi.DD.…`, `Slide.…`) is `NameUnresolved` at runtime.
- Generate `SC.Tags2.Tags.<Page>.Config.xml` (`gen_tags_config.py`): `<Tag Id="<TagId>">` → OPC UA
  nodeid, under the device. `X1_PLC` must also exist in the project's `SC.Tags2.Devices.*` config.
- nodeids are **best-effort** (`ns=3;s="seg"."seg"[idx]…`) — verify against the PLC or resolve via
  Openness `resolve_binding`.
- TIA wraps symbolic names in `"…"`; **strip the quotes** (a literal `"` breaks the XAML attribute),
  keep the dotted path.

## Controls
- **MFA controls** (`UcFunctionButton`/`UcMfaButtons`/…) need a runtime `SC.Mfa.<Component>.Config`
  or they render *"SC.Mfa.<comp>.Config is missing"*. Use them only for real MFA function selectors;
  for ordinary commands use **`ButtonUserLock` + `Command="{Binding SetTagCommand}"` +
  `CommandParameter="tag@value"`**.
- Property-name traps: `VerticalLED`/`VerticalLEDBool` bind **State**; `AngularPosition` binds
  **Angle**; `UcMfaButtons` needs `MfaProperties.InitForPicD="true"`.
- **Colors via tokens only** (`Color_L`/`Color_P`/`Color_F`), never hex/WPF names; no inline WPF fonts on `SC.*` controls.

## Layout
- Standard page = **1792×792**, one-space indentation, fixed root namespace block (default ns last).
- Re-lay-out in PicD style; **don't pixel-copy** TIA coordinates (its canvas is 1920×920). Favour an
  8 px grid (off-grid only warns).
- **Repetitive screens** (cam tables, parameter grids) → generate the XAML with a Python loop
  (see `templates/gen_1080_mfa.py`, `gen_4040_mfa.py`), don't hand-write every control.

## Process
- TIA Portal screens come out via Openness (`tia_export_one.py`); the verbose XML → clean JSON
  (`tia_extract.py`) → build. Always `validate.py` and fix every ERROR before presenting.
- The editor re-saves files (bumps version/date, normalizes binding spacing, snaps divider heights);
  that's expected — don't "fix" the editor's own output.
