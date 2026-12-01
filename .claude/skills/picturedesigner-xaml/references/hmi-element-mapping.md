# HMIElement → Control property mapping

When a control is bound to a PLC **HMIElement** (a typed UDT), the editor knows which member of that UDT feeds each control property. This table is distilled from `HmiElementConfig.xml` (the authoritative config, bundled next to this file). Use it to pick the correct sub-field after the element path.

Read it as: for `<Control>` bound to an element of `<UDT DataType>`, property `X` binds to member `Y` (relative to the element). Combine with the access direction from the page (`.ToHMI.` / `.FromHMI.`) and the element path.

## ValueBlockSimple
- UDT `…_OutputField`: Visibility→`Visible`, Value→`Value`, Precision→`DecimalPlaces`
- UDT `…_StateWithValue`: Visibility→`ActValue.Visible`, Value→`ActValue.Value`, Precision→`ActValue.DecimalPlaces`

## TextBlockControl
- UDT `…_OutputfieldString`: Text→`Value`
- UDT `…_OutputField` (showing a unit): Text→`Unit`

## VerticalLED  (binds **State**, not Value)
- UDT `…_Indicator` / `…_StateWithValue`: Visibility→`Visible`, State→`State`

## GaugeSimple & BarGraphSimple
- UDT `…_GaugeWithType`: Visibility→`State.Visible`, Value→`State.ActValue.Value`, Precision→`State.ActValue.DecimalPlaces`, Unit→`State.ActValue.Unit`, MinValue→`Min`, MaxValue→`Max`, UpperWarningThreshold→`UpperLimitWarning`, UpperErrorThreshold→`UpperLimitError`, LowerWarningThreshold→`LowerLimitWarning`, LowerErrorThreshold→`LowerLimitError`, DragPointerValue→`DragPointer.Value`

## ValueBoxUserLock (two-way input)
- UDT `…_InputField`: Visibility→`Visible`, ToHmi.Value→`Value`, FromHmi.Value→`Value`, Precision→`DecimalPlaces`, MinValue→`Min`, MaxValue→`Max`
  → emit as `Value="{PicDTagBinding <path>.Value,FromHMI=<path>.Value,FallbackValue=0}"`

## CheckBoxUserLock
- UDT `…_CheckBox`: Visibility→`Visible`, ToHmi.IsChecked→`Selected`, FromHmi.IsChecked→`Actuated`, IsEnabled→`Enabled`
  → `IsChecked="{PicDTagBinding <path>.Selected,FromHMI=<path>.Actuated}"`

## RadioButtonUserLock
- UDT `…_RadioButton`: same members as CheckBox (Selected / Actuated / Enabled)

## TextBoxUserLock
- UDT `…_InputFieldString`: Visibility→`Visible`, Text→`Value`, IsEnabled→`Enabled`

## ButtonUserLock
- UDT `…_Button`: Visibility→`Visible`, IsEnabled→`Enabled`, Command→`SetTagCommand`, CommandParameter→`Actuated`

## ButtonLedUserLock
- UDT `…_Button`: as ButtonUserLock plus State→`Indicator.State`

## VerticalValve / HorizontalValve
- UDT `…_State`: Visibility→`Visible`, ValveType→`Type`, ValveState→`State`, ShowBmk→`VisibleText`, Bmk→`Text`

## PropValve
- UDT `…_PropValve`: Precision→`Precision`, MinValue→`Set.MinValue`, MaxValue→`Set.MaxValue`, ValueTop→`Set.Value`, DragValueTop→`Set.DragpointValue`, ValueBottom→`Act.Value`, DragValueBottom→`Act.DragpointValue`, Unit→`Unit`, Bmk→`BMK`

> For controls or UDTs not listed here, open `HmiElementConfig.xml` directly — it is the source of truth and may contain project-specific additions.
