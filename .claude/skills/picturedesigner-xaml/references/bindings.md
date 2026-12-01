# Bindings & Markup Extensions

Authoritative source: `PictureDesigner_XAML_Format.pdf` §3–4. A property value is either a literal (`Width="120"`) or a markup extension. **No space after the comma** in PicD extensions; the spelling below is what the real export writes.

## PicDTagBinding — PLC tag

```
{PicDTagBinding <TagPath>,FromHMI=<WriteTag>,FallbackValue=<value>,UpdateSourceEvent=Actuated,InvertBool=true}
```

Only the tag path is mandatory; the rest are optional.

| Param | Meaning |
|---|---|
| 1st (positional) | tag path, no key name |
| `FromHMI=` | write-back tag for two-way input controls |
| `FallbackValue=` | value when the tag is unavailable (any string; may be empty) |
| `UpdateSourceEvent=Actuated` | write on release instead of immediately |
| `InvertBool=true` | invert a bool |

### Tag-path conventions

| Part | Meaning |
|---|---|
| `X0_PLC.…` | fully-qualified PLC path (machine X0). Real projects also use names like `X1_PLC.…` or a device id such as `L1+T0_PLC` (Component `L1`). |
| `#.…` | **placeholder for the current component**, resolved at runtime (e.g. `#.Hmi_Data.Mot[1].Speed`). Use this when the control belongs to the component the page is opened for. |
| `[index]` | array index in a structure (`GraphInfos[0].StepsCount`, `Mot[1].Speed`) |
| `.ToHMI.…` | read path of an HMI structure (PLC → HMI) |
| `.FromHMI.…` | write path of an HMI structure (HMI → PLC) |
| `.Value` `.Visible` `.State` `.MinValue` `.MaxValue` | standard sub-fields |
| `.UpperLimitWarning.Value` `.UpperLimitError.Value` | threshold sub-fields |
| `.DecimalPlaces` `.Unit` | numeric display metadata |

Which sub-field a given control+property needs depends on the PLC HMIElement UDT — see `hmi-element-mapping.md`.

**Escaping** special characters in tag names: `,` → `%C%`, `=` → `%E%`, `'` → `%A%`. A literal **double-quote `"` cannot appear in a tag path** — it closes the XAML attribute and breaks the file. TIA Portal exports wrap symbolic names in `"…"` (`"hmi.DD.Slide.posTdc"`, `"Slide.Act".force`); strip those wrapping quotes and keep the dotted path verbatim (`hmi.DD.Slide.posTdc`, `Slide.Act.force`).

> **Device-id prefix is mandatory for runtime resolution.** SC.Tags2 resolves a tag by its **first path segment = device id** (the HMI connection name). An unqualified path — a TIA namespace like `hmi.…` or a bare DB name like `Slide.…`/`PARAM.…` — loads fine in the editor but is **`NameUnresolved`** on the deployed page (*"device id 'hmi' is not included in sc.tags2 configuration"*). Always prefix with a **configured device id** (`X0_PLC.…`) or the component placeholder `#.…`. Get the real prefix + correct UDT sub-fields from the `my-server` MCP (`list_hmi_connections`, `resolve_binding`), or ask the user.

**Unknown tag path:** when the user hasn't given one, prefer the component placeholder `#.<Struktur>.<Signal>` if it belongs to the current component, otherwise insert the XML-safe marker `X1_PLC.TODO_Struktur.TODO_Signal` (never use `<…>` angle brackets in an attribute — that breaks the XAML) and list every placeholder you inserted.

Examples:
```
Value="{PicDTagBinding X0_PLC.G7_HMI.GraphInfos[0].StepsCount,FallbackValue=9999}"
Value="{PicDTagBinding #.Hmi_Data.Mot[1].RmsCurrentRelativ.ToHMI.ActValue.Value,FallbackValue=0}"
Visibility="{PicDTagBinding #.Hmi_Data.Mot[1].DriveDiagNumber.ToHMI.Visible,FallbackValue=Visible}"
```

## TextRes — localized text

```
{TextRes  Key=<Key>, Category=SC.PicD.<Category>, BindingFallbackValue=<fallback> }
```

- **Two spaces** after `TextRes` and a space before `}` — both are in the real export, keep them.
- `Key` is a descriptive **PascalCase** identifier (the Schuler standard, e.g. `FunctionSelection`, `OilTemperature`) or a number. Avoid a `key` prefix.
- `Category` = `SC.PicD.<PageName>` (page file name without `.xaml`); deeper categories like `SC.PicD.<Proj>.Texts` also exist.
- `BindingFallbackValue` = the literal text shown if the resource is missing — the human-readable label.
- **A value containing a `,`, `=`, or `}` MUST be single-quoted**: `BindingFallbackValue='Grenzen Öltemp., -stand'`, `BindingFallbackValue='Zähler = 0'`. In a markup extension an unquoted comma is an argument separator (page **fails to load** with *"Unerwartetes Token 'String' … MarkupExtension"*) and an unquoted `=` starts a new property assignment, so the text after it is read as a malformed property name (*"Der falsch formatierte Eigenschaftsname … kann nicht analysiert werden"*). Same applies to any markup-extension value (`PicDTagBinding` FallbackValue, etc.). The generator helpers should auto-quote: `q(v) = f"'{v}'" if any(c in v for c in ",=}") else v`.

See `text-resources.md` for the companion `0x0407_de-DE_SC.PicD.<Page>.xml` text file you can generate alongside the page.

## PicDPDat — product data

```
DataContext="{PicDPDat <PDatPath>,FallbackValue=}"
Value="{PicDPDat <PDatPath>,Property=<Prop>,FallbackValue=0}"
```

Two forms exist:
- **Dotted, no FallbackValue** — `{PicDPDat L1.SubGroup1.Checkbox}` — observed in a **real exported page** (PictureDesigner 1.0.3.172). **Default to this** unless the project says otherwise.
- **Slash + FallbackValue** — `{PicDPDat ProductionData/Recipe1,FallbackValue=}` (and `…,Property=Speed,FallbackValue=0`) — the form documented in the spec PDF.

Both are valid spellings; they differ by project/version. When you emit PDat controls, mention to the user which form you used and that the other exists, so they can confirm against their project.

## PicDVariableBinding / PicDLocalVariableBinding

```
{PicDVariableBinding MyGlobalVar,FallbackValue=0}
{PicDLocalVariableBinding MyLocalVar,FallbackValue=0}
```

Local = lives only while the page is open. A local variable **must** be declared as a `VariableInitializer` in `UserControl.Resources` (see controls.md).

## UserLevel

```
{UserLevel Key=AdminLevel, Category=SC.PicD.MyProject.Users, FallbackValue=2 }
```

## PicDSubPage

Source side uses the extension; target side uses a plain WPF binding:
```
{PicDSubPage MySubPage, XamlTarget=Foo.xaml}     <!-- source -->
{Binding SubPages[MySubPage]}                      <!-- target -->
```

## Standard WPF Binding (commands etc.)

- Command buttons: `Command="{Binding SetTagCommand}"` plus a **literal** `CommandParameter="Tag@Value"` (e.g. `Plant.M1.Start@1`). If the command is `None`, omit both.
- LinkedMarker: `LineMarker.LinkedMarker="{Binding ElementName=LineMarker1}"`.

## TextCategory (text-list controls) — literal string, not an extension

```
TextCategory="SC.PicD.<Proj>.Texts::TextList1"
```
The `::` separates category and the concrete TextList. Same format inside `<TextCategoryDescription Category="…::…" />` in ComboBox sub-nodes.

## BoolExpression (multi-tag bool) — sub-node, not an attribute

To drive a bool property (e.g. Visibility, IsEnabled) from several tags, write a sub-node instead of an attribute. `$0`, `$1` … map to the `BoolParameter` entries in order:
```xml
<BarGraphSimple:BarGraphSimple.Visibility>
 <BoolExpression Expression="$0 AND NOT $1">
  <BoolExpression.ResultOption>
   <ResultOption TrueValue="Visible" FalseValue="Collapsed" />
  </BoolExpression.ResultOption>
  <BoolParameter Value="{PicDTagBinding Tag1}" />
  <BoolParameter Value="{PicDTagBinding Tag2}" />
 </BoolExpression>
</BarGraphSimple:BarGraphSimple.Visibility>
```
