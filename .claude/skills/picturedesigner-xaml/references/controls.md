# Control Catalog

Authoritative source: `PictureDesigner_XAML_Format.pdf` §6 (full per-control detail and examples). This file is the working catalog.

## Element shape & attribute order (every control)

The tag prefix **equals the control's TechnicalName**, and the `xmlns:` is declared **inline on the element** (not on the UserControl), even when repeated:

```xml
<TechnicalName:TechnicalName x:Name="…" Canvas.Left="…" Canvas.Top="…" Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="…" Height="…" …control-specific… xmlns:TechnicalName="clr-namespace:…;assembly=…" />
```

Stable attribute order: `x:Name` → `Canvas.Left` → `Canvas.Top` → `Panel.ZIndex` → `Visibility` → `IsHitTestVisible` (only on non-clickable controls) → `Width` → `Height` → control-specific → inline `xmlns:`.

- `Panel.ZIndex="1"` is written on essentially every control by the current editor.
- `Visibility` is **always** written (Visible | Collapsed | Hidden), even at default.
- `IsHitTestVisible="False"` only for non-clickable controls (labels, values, LEDs, lines, charts, images); omit on buttons/inputs.
- No thematic prefixes (`hyd:`, `safety:`) — always TechnicalName.

## Property-name traps (get these right)

- **VerticalLED / VerticalLEDBool** bind **`State`**, not `Value`.
- **AngularPosition / AngularPositionCompact** bind **`Angle`**, not `Value`.
- **ComboBoxUserLock / PDatComboBox** use the attached **`ComboBoxProperties.SelectedValue`** and a `ComboBoxProperties.ValueSelection` sub-node (even empty → `<TextKeyValueList />`).
- **GaugeSimple** additionally has `Precision`, `Unit`, `ImageSource`.
- **UcMfaButtons** must always carry `MfaProperties.InitForPicD="true"`.
- PDat controls take data via `DataContext="{PicDPDat …}"`.
- `ContentControl` is the only control from the System namespace.

---

## 6.1 Standard controls — `clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf`

| TechnicalName | Default W×H | Purpose | Key properties |
|---|---|---|---|
| TextBlockControl | 128×32 | static/bound text, labels | `Text` (literal/TextRes/tag), `TextVerticalAlignment` |
| TextBlockDebug | 128×24 | debug-only text | as TextBlockControl |
| ValueBlockSimple | 96×32 | numeric display | `Value`, `TextVerticalAlignment` |
| ValueBoxUserLock | 96×32 | numeric input + limits | `Value` (FromHMI), `MinValue`, `MaxValue`, `DialogTitle` |
| GaugeSimple | 208×200 | gauge w/ thresholds | `Value`, `Min/MaxValue`, `Upper/LowerWarning/ErrorThreshold`, `Precision`, `Unit`, `ImageSource` |
| BarGraphSimple | 224×224 | vertical bar w/ thresholds | `Value`, `Min/MaxValue`, `Upper/LowerWarning/ErrorThreshold` |
| AngleChart | 296×296 | angle chart | `ActualValue`, `X1Value1From/To`, `Y1…`, `Z1…` |
| AngularPosition / …Compact | 200×200 / 96×96 | angle display | **`Angle`**, `Min/MaxValue` |
| VerticalLED / VerticalLEDBool | 8×32 | status LED | **`State`** |
| StateGauge / StateGaugeLarge | 40×40 / 96×96 | status gauge | `Value` |
| SystemStatus | 36×46 | status text | `Text` |
| ProgressbarGoodBad | 224×18 | good/bad bar | `Value` |
| Boller | 42×28 | bool indicator | `Value` (InvertBool), `LineMarker.LinkedMarker` |
| ButtonInvisible | 184×32 | invisible click area | `Command`, `CommandParameter` |
| ButtonUserLock | 184×32 | button | `Content`, `Command`, `CommandParameter`, `RequiredUserLevel` |
| ButtonLedUserLock | 184×48 | button + status LED | as ButtonUserLock |
| CheckBoxUserLock | 184×32 | checkbox (two-way) | `IsChecked` (FromHMI), `Content`, `Command` |
| RadioButtonUserLock | 184×32 | radio | `IsChecked` (FromHMI), `GroupName`, `Content`, `IsEnabled` |
| ComboBoxUserLock | 224×32 | combo | `ComboBoxProperties.SelectedValue` + ValueSelection sub-node |
| TextBoxUserLock | 224×32 | string input | `Text` (FromHMI) |
| EllipseSimple / RectangleSimple | 96×96 | shapes | `Fill`, `Stroke`, `StrokeThickness` |
| LineSimple | — | separator line | `StrokeThickness`, `Stroke` (`Color_P`/`Color_F`) |
| ImageSimple | 48×48 | single image | `ImagePath` |
| ImageListSimple | 96×96 | indexed image list | `SelectedIndex`, `DefaultImage` + `ImageObject` sub-nodes |
| LineMarker | 320×40 | marker for LinkedMarker | (`x:Name` referenced by others) |
| PicDTabControl | 800×600 | tab host | `PicDTabItem` sub-nodes |

Examples:
```xml
<TextBlockControl:TextBlockControl x:Name="LblTagA" Canvas.Left="480" Canvas.Top="24" Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="128" Height="32" Text="{TextRes  Key=OilTemperature, Category=SC.PicD.MyPage, BindingFallbackValue=Öltemperatur }" TextVerticalAlignment="Center" xmlns:TextBlockControl="clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf" />
<ValueBlockSimple:ValueBlockSimple x:Name="Vb1" Canvas.Left="64" Canvas.Top="48" Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="96" Height="32" Value="{PicDTagBinding X0_PLC.G7_HMI.GraphInfos[0].StepsCount,FallbackValue=9999}" TextVerticalAlignment="Center" xmlns:ValueBlockSimple="clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf" />
<VerticalLED:VerticalLED x:Name="VLed" Canvas.Left="328" Canvas.Top="32" Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="8" Height="28" State="{PicDTagBinding X0_PLC.VmkInUse11,FallbackValue=}" xmlns:VerticalLED="clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf" />
<RectangleSimple:RectangleSimple x:Name="Bg1" Canvas.Left="0" Canvas.Top="0" Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="200" Height="80" StrokeThickness="1" Fill="Color_F" Stroke="Color_F" xmlns:RectangleSimple="clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf" />
<CheckBoxUserLock:CheckBoxUserLock x:Name="Chk1" Canvas.Left="0" Canvas.Top="0" Panel.ZIndex="1" Visibility="Visible" Width="184" Height="32" Content="Auto" IsChecked="{PicDTagBinding Plant.M1.Auto,FromHMI=Plant.M1.AutoSet}" xmlns:CheckBoxUserLock="clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf" />
<ButtonInvisible:ButtonInvisible x:Name="BtnInv1" Canvas.Left="0" Canvas.Top="0" Panel.ZIndex="1" Visibility="Visible" Width="184" Height="32" Command="{Binding SetTagCommand}" CommandParameter="Plant.M1.Start@1" xmlns:ButtonInvisible="clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf" />
```

GaugeSimple binds many sub-fields (see hmi-element-mapping.md). ImageListSimple / ComboBox / TabControl / ContentControl carry **sub-nodes** — see "Container sub-nodes" below.

---

## 6.2 Safety elements — `clr-namespace:SC.Lib.Gui.Wpf.SafetyElements;assembly=SC.Lib.Gui.Wpf`
Default 72×72, one bool status property each. TechnicalNames: `BeltStop, EmergencyStop, LiftGate, Lock, MachineZone, PhotoElectricSensorLightBarrier, SafePosition, SafetyGate, SafetyQuit, SafetySwitch, ScanningArea, ToolingChangingStation, TwoHandConsole, WiredSwitchHousingWithEmergencyAndEnablingSwitch`.
```xml
<EmergencyStop:EmergencyStop x:Name="EStop1" Canvas.Left="0" Canvas.Top="0" Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="72" Height="72" xmlns:EmergencyStop="clr-namespace:SC.Lib.Gui.Wpf.SafetyElements;assembly=SC.Lib.Gui.Wpf" />
```

## 6.3 Hydraulic elements — `clr-namespace:SC.Lib.Gui.Wpf.HydElements;assembly=SC.Lib.Gui.Wpf`
Default 120×40. TechnicalNames: `Filter, FlowSensor, HorizontalValve, VerticalValve, PropValve, Motor, PressureSensor, PressureSwitch, TemperatureSensor`. (Valve binding members in hmi-element-mapping.md.)
```xml
<Motor:Motor x:Name="Motor" Canvas.Left="344" Canvas.Top="32" Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="120" Height="40" xmlns:Motor="clr-namespace:SC.Lib.Gui.Wpf.HydElements;assembly=SC.Lib.Gui.Wpf" />
```

## 6.4 MFA controls — `clr-namespace:SC.Mfa.Client.UserControls;assembly=SC.Mfa.Client`
| TechnicalName | Key attached props |
|---|---|
| UcFunctionButton | `MainText`, `MfaProperties.FunctionNumber`, `MfaProperties.Component` |
| UcGroupTextBlock | `GroupText`, `MfaProperties.FunctionNumber` |
| UcMfaButtons | `MfaProperties.SelectedMfaFunction`, `MfaProperties.Component`, **`MfaProperties.InitForPicD="true"`** |
| UcModeButton | `MfaProperties.MfaMode` |
| UcOptionButton | `MfaProperties.OptionIndex` |
```xml
<UcFunctionButton:UcFunctionButton x:Name="MfaFn1" Canvas.Left="16" Canvas.Top="424" Panel.ZIndex="1" Visibility="Visible" Width="240" Height="48" MainText="Enter text" MfaProperties.FunctionNumber="1" xmlns:UcFunctionButton="clr-namespace:SC.Mfa.Client.UserControls;assembly=SC.Mfa.Client" />
<UcMfaButtons:UcMfaButtons x:Name="MfaCtrl" Canvas.Left="16" Canvas.Top="536" Panel.ZIndex="1" Visibility="Visible" Width="880" Height="240" MfaProperties.SelectedMfaFunction="0" MfaProperties.InitForPicD="true" xmlns:UcMfaButtons="clr-namespace:SC.Mfa.Client.UserControls;assembly=SC.Mfa.Client" />
```

> **Runtime caveat — MFA controls need a config, or they show "SC.Mfa.&lt;comp&gt;.Config is missing".** `UcFunctionButton`, `UcMfaButtons`, `UcModeButton`, `UcOptionButton` resolve at runtime against a central MFA configuration `SC.Mfa.<Component>.Config` (component from the toolbar, e.g. `M1`). Without that config they render the placeholder error and do nothing. Only use them for a genuine **MFA machine-function selector**. For ordinary command buttons (set a tag, increment, open a popup, product-data online/offline/takeover/undo) use **`ButtonUserLock`** with `Command="{Binding SetTagCommand}"` + literal `CommandParameter="tag@value"` — self-contained, no MFA config needed. Note `SetTagCommand` sets a fixed value (it can't do TIA-style increment/decrement), and it can't open a popup screen.

## 6.5 PDat controls — `clr-namespace:SC.PDat.Client.Gui.Desktop;assembly=SC.PDat.Client`
Datacontext via `DataContext="{PicDPDat …}"`. TechnicalNames: `PDatCheckbox, PDatComboBox, PDatTextBox, PDatValueBox, PDatVerificationControl` (32×32, non-clickable). **`PDatPortableStrap`** (232×32) lives in a different assembly: `clr-namespace:SC.PicDRT.Client.Gui.Desktop.Controls;assembly=SC.PicDRT.Client`.
```xml
<PDatValueBox:PDatValueBox x:Name="PDatValueBox" Canvas.Left="536" Canvas.Top="144" Panel.ZIndex="1" Visibility="Visible" Width="96" Height="32" DataContext="{PicDPDat ProductionData/Recipe1,FallbackValue=}" xmlns:PDatValueBox="clr-namespace:SC.PDat.Client.Gui.Desktop;assembly=SC.PDat.Client" />
```

## 6.6 PicDRT controls — `clr-namespace:SC.PicDRT.Client.Gui.Desktop.Controls;assembly=SC.PicDRT.Client`
`ButtonPdfDialog` (`ButtonImage`, `ButtonWidth`, `PdfDocument`, `SearchText`), `TextBlockTextListControl` (`Text`, `TextIndex`), `PDatPortableStrap`.

## 6.7 Other SPACE controls
| TechnicalName | Namespace · main props |
|---|---|
| ContentControl | `clr-namespace:System.Windows.Controls;assembly=PresentationFramework` · `SubPageProperties.SelectedSubPage`, `ClipToBounds`, SubPages sub-node |
| UcValueLogClientSmall/Big | `clr-namespace:SC.VLog.Client.Client.Gui.Desktop;assembly=SC.VLog.Client` · `VLogProperties.ControlName` |
| UcSynPopup | `clr-namespace:SC.Syn.Client.MVVM.Desktop;assembly=SC.Syn.Client` · `PicDSynoptics.Address`, `.Invert` |
| UcSynopticControl | `clr-namespace:SC.Syn.Client;assembly=SC.Syn.Client` · `PicDSynoptics.Address` |
| UcGraphOverview / …Reduced | `clr-namespace:SC.S7G.Client.ClientControls.MVVM;assembly=SC.S7G.Client` · `PicDS7G.GraphBlockName` |
| MaDaListDialogButton | `clr-namespace:SC.MaDa.Client.Gui.Desktop;assembly=SC.MaDa.Client` · `ButtonImage`, `ButtonWidth` |

> SubXCtrl plugins (`SC.SubXCtrl.*`, `SCX.SubXCtrl.*`) add more controls at runtime; the tag schema (TechnicalName prefix, inline xmlns) is identical, but pull the CLR namespace + properties from the plugin assembly.

---

## Container sub-nodes

A control with children is **not** self-closing.

**ContentControl** — hosted sub-pages:
```xml
<ContentControl:ContentControl x:Name="MainContent" Canvas.Left="312" Canvas.Top="136" Panel.ZIndex="1" Visibility="Visible" Width="440" Height="168" SubPageProperties.SelectedSubPage="Sub2A.xaml" ClipToBounds="True" xmlns:ContentControl="clr-namespace:System.Windows.Controls;assembly=PresentationFramework">
 <SubPageProperties.SubPages>
  <PicDSubPageCollection>
   <PicDSubPage Index="0" XamlFile="Sub2A.xaml" />
   <PicDSubPage Index="1" XamlFile="Sub2B.xaml" />
  </PicDSubPageCollection>
 </SubPageProperties.SubPages>
</ContentControl:ContentControl>
```

**ComboBox** — text-list (A) or image-list (B); empty list still written:
```xml
<ComboBoxProperties.ValueSelection>
 <TextCategoryDescription Category="SC.PicD.TEST_TEXTLIST::TextList1" />
</ComboBoxProperties.ValueSelection>
```
```xml
<ComboBoxProperties.ValueSelection>
 <TextKeyValueList>
  <TextKeyValue Value="1" Category="#SCImage#" Key="Play.svg" />
  <TextKeyValue Value="2" Category="#SCImage#" Key="Stop.svg" />
 </TextKeyValueList>
</ComboBoxProperties.ValueSelection>
```
```xml
<ComboBoxProperties.ValueSelection>
 <TextKeyValueList />
</ComboBoxProperties.ValueSelection>
```

**ImageListSimple** — `<ImageObject Index="…" Path="…" [ImageTransformation="Rotate180"] />` children (DtImageList uses `<DtImageObject>`).

**PicDTabControl** — `<PicDTabItem Text="{TextRes …}" XamlFile="Tab1.xaml" [OverrideComponent="X1"] />` children.

---

## VariableInitializer (page resources)

Local/global variables go in `UserControl.Resources`. `IsLocal="True"` = page-local. Typed initial values: `LongValue` / `DoubleValue` / `BoolValue` / `StringValue`.
```xml
<UserControl.Resources>
 <VariableInitializer x:Key="var0" InitMode="Once" VariableName="MyVar" IsLocal="True" LongValue="0" />
</UserControl.Resources>
```
Scalable pages also add `<sys:Double x:Key="AppliedScaleFactor">1.5</sys:Double>` here.
