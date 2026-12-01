# Text resources (TextRes) & the companion de-DE file

Labels are emitted as `TextRes` bindings (see bindings.md). For the labels to resolve, the project needs a text-resource file per language and category. **Always generate the German file alongside the XAML** (one `<Text>` per `TextRes` key on the page).

## File

- **Name:** `0x0407_de-DE_` + the **exact `Category`** + `.xml` — e.g. category `SC.PicD.MyPage` → file `0x0407_de-DE_SC.PicD.MyPage.xml`. The name part after the `0x0407_de-DE_` culture prefix **must equal `<Category name>` byte-for-byte: keep the dots, do NOT convert them to underscores.** (The old `SC_PicD_…` form is wrong — it differs from the dotted category and is ambiguous once the page name itself contains underscores, e.g. `1080_Auto_Cams_MFA`.)
- **Structure:**
```xml
<?xml version="1.0" encoding="utf-8"?>
<Schuler.Core.TextService cultureLCID="0x0407" cultureName="de-DE">
  <Category name="SC.PicD.<PageName>">
    <Text key="FunctionSelection" value="Funktionsanwahl" />
    <Text key="OilTemperature" value="Öltemperatur" />
    <!-- one Text per TextRes Key used on the page -->
  </Category>
</Schuler.Core.TextService>
```

## Rules

- One `<Text>` per distinct `TextRes` `Key` on the page; `key` matches the binding's `Key`, `value` is the German text (same as the binding's `BindingFallbackValue`).
- **`Category name` = bindings' `Category` = file name** — one identical string in all three places: the XAML `TextRes` `Category=`, this `<Category name>` attribute, and the file name (`0x0407_de-DE_<Category>.xml`). All dotted, e.g. `SC.PicD.<PageName>`.
- Keys are **descriptive PascalCase** (`OilTemperature`, `HighPressure`, `FunctionSelection`) — the real Schuler convention. No `key`/`keyXyz` prefix.
- XML-escape values in the file (`>` → `&gt;` etc.), e.g. `value="Funktionen &gt; Zieheinrichtung"`.
- Other languages use a different LCID/culture prefix (e.g. `0x0409_en-US_…`, `0x080A_es-MX_…`).

## Runtime behaviour (important)

`TextRes` is resolved by the **project text service**, not by the XAML. On the deployed page a label whose key isn't loaded renders as the literal placeholder **`#SC.PicD.<Page>:Key#`** (e.g. `#SC.PicD.1020_Slide_MFA:TopStop#`). Seeing that means the page is fine but this text file **hasn't been imported / redeployed** yet — it is not a binding error.

- The `BindingFallbackValue` in the `TextRes` extension only shows in the **editor**, never on the deployed runtime — so the companion file is not optional for a working page.
- Hand the `0x0407_de-DE_SC.PicD.<Page>.xml` over with the page and state that it must be imported into the project's text service and the runtime redeployed.
- If the project's text service isn't set up and the user just wants the page readable immediately, offer to **hardcode** the labels (`Text="Oben Halt"`, literal `Content="…"`) instead of `TextRes`. Trade-off: no localization. Only do this when the user opts in.

Two real examples are bundled in `examples/` for reference.
