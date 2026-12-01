# Layout Conventions

PictureDesigner positions everything absolutely on a `Canvas` with `Canvas.Left` / `Canvas.Top`. The editor favours an **8 px grid** but does not enforce it — the real export contains off-grid values (e.g. 33, 58, 809, 27). Aim for multiples of 8 for tidy output, but off-grid is not an error.

Canvas size and the outer container come from the PictureType — see `picture-types.md`.

## Default control sizes (richtwerte from the repo)

| Control | W×H |
|---|---|
| TextBlockControl | 128×32 (label, fit text) |
| ValueBlockSimple / ValueBoxUserLock | 96×32 |
| VerticalLED | 8×32 (≈28 also seen) |
| GaugeSimple | 208×200 |
| BarGraphSimple | 224×224 |
| ImageSimple | 48×48 |
| ImageListSimple | 96×96 |
| ButtonUserLock / CheckBoxUserLock / RadioButtonUserLock / ComboBoxUserLock | 184×32 (combo 224×32) |
| ButtonLedUserLock | 184×48 |
| UcFunctionButton | 240×48 |
| UcMfaButtons | 880×240 |
| PDat input controls | 40–224×32 |
| Safety elements | 72×72 |
| Hydraulic elements | 120×40 |

## Vertical rhythm & columns

- Label+value rows typically step by **48 px** (tops 120, 168, 216, 264, …).
- A labeled-input layout: label column ≈ x=80, value/input column ≈ x=400, units/LEDs just right of the value.
- Two-column full page (1792 wide): second column mirrored right (labels ≈ x=1040, inputs ≈ x=1360), with a `LineSimple` section underline near the top of each column.
- Headings sit ~24–48 px above the first row, often with a thin `LineSimple` underline.

## Attribute defaults

- Static, non-clickable display elements (labels, values, LEDs, lines, images, charts): add `IsHitTestVisible="False"`. Clickable controls (buttons, checkboxes, inputs) omit it.
- `Visibility="Visible"` is always written; use a `PicDTagBinding …Visible` when visibility is data-driven.
- `Panel.ZIndex="1"` is written on essentially every control by the current editor (see controls.md, attribute order).
