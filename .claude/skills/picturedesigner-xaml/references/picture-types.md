# PictureTypes — canvas size & container

The PictureType decides the canvas size and the outer container. Pick the one that matches what the user is building (default **Standard** for a normal SPACE page). Full detail is in `PictureDesigner_XAML_Format.pdf` §1.6.

| PictureType | Canvas (Width×Height) | Container | Dialog | Notes |
|---|---|---|---|---|
| **Standard** | 1792×792 | `BorderSimple Fill="Color_L"` | no | default full page |
| **StatusScreen** | 880×792 | `BorderSimple Fill="Color_L"` | no | sub-page / status panel |
| **ActValScreen** | 800×104 | `BorderSimple Fill="Color_L"` | no | Canvas gets `Margin="8,8,41,8"` |
| **CompactViewScreen** | 1148×632 | `BorderSimple Fill="Color_L"` | no | |
| **CompactActValScreen** | 501×122 | `BorderSimple Fill="Color_L"` | no | light palette |
| **BigViewScreen** | 1920×1080 | `BorderSimple` (no Fill) | no | scalable — see below |
| **Dialog-Full** | 1739×707 | `DialogBorder` | yes | `DialogSize="Full"` |
| **Dialog-Half** | 843×707 | `DialogBorder` | yes | `DialogSize="Half"` |
| **Dialog-Third** | 544×707 | `DialogBorder` | yes | `DialogSize="Third"` |
| **Dialog-Third 2/3 Height** | 544×443 | `DialogBorder` | yes | `DialogSize="Third_2_3_Height"` |
| **Dialog-Third 1/3 Height** | 544×179 | `DialogBorder` | yes | `DialogSize="Third_1_3_Height"` |
| **CustomizeScreen** | free (default 880×792) | `BorderSimple Fill="Color_L"` | no | only type with editable size |

## Header / size rules

- **Non-dialog types:** the `UserControl` carries `d:DesignHeight="500" d:DesignWidth="1000"`, and the **Canvas** carries `Width`/`Height` = the content size from the table.
- **Dialog types:** the `UserControl` carries `DialogBorder.DialogSize="…"` (instead of design size), a `<DialogBorder>` is inserted between `BorderSimple` and `Canvas`, and the **Canvas has no Width/Height** attributes.
- **BigViewScreen:** container is `<BorderSimple>` **without** `Fill`; a `<sys:Double x:Key="AppliedScaleFactor">1</sys:Double>` goes in `UserControl.Resources`, and every scalable control gets `SPACEGeometry.ScaleFactor="{StaticResource AppliedScaleFactor}"`.

## Container shapes

Standard / Status / Compact (SPACE, non-dialog):
```xml
<BorderSimple Fill="Color_L">
 <Canvas Width="1792" Height="792">
  <!-- controls -->
 </Canvas>
</BorderSimple>
```

Dialog:
```xml
<BorderSimple Fill="Color_L">
 <DialogBorder Title="{TextRes  Key=DialogTitle, Category=SC.PicD.MyProj, BindingFallbackValue=Title }" Button1Visibility="Collapsed" Button2Visibility="Collapsed">
  <Canvas>
   <!-- controls -->
  </Canvas>
 </DialogBorder>
</BorderSimple>
```

ActValScreen — note the Canvas margin:
```xml
<BorderSimple Fill="Color_L">
 <Canvas Width="800" Height="104" Margin="8,8,41,8">
  <!-- controls -->
 </Canvas>
</BorderSimple>
```

> Other (non-SPACE) project types use a different container: **Desktop** → `DtBorder`, **BigView** → `BorderSimple` without Fill. This skill targets **SPACE**; only deviate if the user explicitly asks for another project type.
