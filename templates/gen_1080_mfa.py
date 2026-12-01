#!/usr/bin/env python3
"""Generate the PictureDesigner page 1080_Auto_Cams_MFA.xaml + its de-DE text file
from the known structure of TIA screen '1080 Auto Cams' (16-cam table).

A 16-row cam table is regular, so we emit it programmatically rather than by hand.
"""
import os

CAT = "SC.PicD.1080_Auto_Cams_MFA"
WPF = "clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf"
MFANS = "clr-namespace:SC.Mfa.Client.UserControls;assembly=SC.Mfa.Client"
OUT_XAML = r"C:\Users\Schuler\Downloads\1080_Auto_Cams_MFA.xaml"
# File name MUST equal the category: 0x0407_de-DE_ + <Category verbatim, dots kept> + .xml
OUT_TXT = r"C:\Users\Schuler\Downloads\0x0407_de-DE_" + CAT + ".xml"

# Set to a configured SC.Tags2 device id (e.g. "X0_PLC") to make tags resolve at runtime.
# Empty = verbatim TIA names (load fine in the editor, NameUnresolved at runtime).
PREFIX = ""


def tag(path):
    return (PREFIX + "." + path) if PREFIX else path


# --- TextRes catalogue (key -> German value) ---------------------------------
TEXTS = {
    "Title": "Automatik-Nocken",
    "ColNr": "Nr.",
    "ColPreselect": "Vor-wahl",
    "ColStatus": "Status",
    "ColSwitchOn": "Einschalten",
    "ColSwitchOff": "Ausschalten",
    "ColDescription": "Bezeichnung",
    "UnitMm": "mm",
    "MfaOnline": "Online",
    "MfaOffline": "Offline",
    "MfaHelp": "Hilfe",
}


def q(v):
    # Single-quote a markup-extension value containing a separator (',' '=' '}'), else PicD
    # reads the text after it as a new/malformed property name and the page fails to load.
    return f"'{v}'" if any(c in v for c in ",=}") else v


def res(key):
    return f"{{TextRes  Key={key}, Category={CAT}, BindingFallbackValue={q(TEXTS[key])} }}"


def lbl(nm, x, y, w, key):
    return (f'<TextBlockControl:TextBlockControl x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="32" '
            f'Text="{res(key)}" TextVerticalAlignment="Center" '
            f'xmlns:TextBlockControl="{WPF}" />')


def lit(nm, x, y, w, text):  # literal (non-localized) label, e.g. row numbers
    return (f'<TextBlockControl:TextBlockControl x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="32" '
            f'Text="{text}" TextVerticalAlignment="Center" xmlns:TextBlockControl="{WPF}" />')


def vbox(nm, x, y, w, t):
    return (f'<ValueBoxUserLock:ValueBoxUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="32" '
            f'Value="{{PicDTagBinding {t},FromHMI={t},FallbackValue=0,UpdateSourceEvent=Actuated}}" '
            f'xmlns:ValueBoxUserLock="{WPF}" />')


def chk(nm, x, y, w, t):
    return (f'<CheckBoxUserLock:CheckBoxUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="32" Content="" '
            f'IsChecked="{{PicDTagBinding {t},FromHMI={t},FallbackValue=}}" '
            f'xmlns:CheckBoxUserLock="{WPF}" />')


def led(nm, x, y, t):
    return (f'<VerticalLED:VerticalLED x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="8" Height="32" '
            f'State="{{PicDTagBinding {t},FallbackValue=}}" xmlns:VerticalLED="{WPF}" />')


def tbox(nm, x, y, w, t):
    return (f'<TextBoxUserLock:TextBoxUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="32" '
            f'Text="{{PicDTagBinding {t},FromHMI={t},FallbackValue=}}" '
            f'xmlns:TextBoxUserLock="{WPF}" />')


def rect(nm, x, y, w):
    return (f'<RectangleSimple:RectangleSimple x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="8" '
            f'Fill="Color_P" StrokeThickness="1" Stroke="Color_P" xmlns:RectangleSimple="{WPF}" />')


def btn(nm, x, y, key, cmdparam=None):
    cmd = (f' Command="{{Binding SetTagCommand}}" CommandParameter="{cmdparam}"' if cmdparam else "")
    return (f'<ButtonUserLock:ButtonUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="240" Height="48" Content="{res(key)}"{cmd} '
            f'xmlns:ButtonUserLock="{WPF}" />')


# --- column geometry ---------------------------------------------------------
X_NR, W_NR = 24, 48
X_CHK, W_CHK = 88, 104
X_STAT_H, W_STAT_H = 200, 80
X_LED = 216
X_ON, W_VAL = 320, 96
X_ON_U, W_U = 424, 40
X_OFF = 488
X_OFF_U = 592
X_DESC, W_DESC = 664, 560
HDR_END = 1224

ctrls = []
# Title + header
ctrls.append(lbl("LblTitle", 24, 8, 400, "Title"))
ctrls.append(lbl("HdrNr", X_NR, 48, W_NR, "ColNr"))
ctrls.append(lbl("HdrPreselect", X_CHK, 48, W_CHK, "ColPreselect"))
ctrls.append(lbl("HdrStatus", X_STAT_H, 48, W_STAT_H, "ColStatus"))
ctrls.append(lbl("HdrSwitchOn", X_ON, 48, 144, "ColSwitchOn"))
ctrls.append(lbl("HdrSwitchOff", X_OFF, 48, 144, "ColSwitchOff"))
ctrls.append(lbl("HdrDescription", X_DESC, 48, 304, "ColDescription"))
ctrls.append(rect("DivHeader", 24, 80, HDR_END - 24))

# 16 cam rows
y = 88
for i in range(1, 17):
    ctrls.append(lit(f"Nr{i}", X_NR, y, W_NR, f"{i}."))
    ctrls.append(chk(f"ChkActive{i}", X_CHK, y, W_CHK, tag(f"hmi.DD.Die.DieFct[{i}].active")))
    ctrls.append(led(f"LedCamOn{i}", X_LED, y, tag(f"DieFct.DieFcts[{i}].CamOn")))
    ctrls.append(vbox(f"ValOn{i}", X_ON, y, W_VAL, tag(f"hmi.DD.Die.DieFct[{i}].startPos")))
    ctrls.append(lbl(f"UnitOn{i}", X_ON_U, y, W_U, "UnitMm"))
    ctrls.append(vbox(f"ValOff{i}", X_OFF, y, W_VAL, tag(f"hmi.DD.Die.DieFct[{i}].endPos")))
    ctrls.append(lbl(f"UnitOff{i}", X_OFF_U, y, W_U, "UnitMm"))
    ctrls.append(tbox(f"Desc{i}", X_DESC, y, W_DESC, tag(f"hmi.DD.Die.DieFct[{i}].description")))
    y += 40

# MFA command-button bar
ctrls.append(rect("DivMfa", 16, 728, 1760))
ctrls.append(btn("BtnOnline", 16, 736, "MfaOnline", tag("hmi.Operate.ProdData.ButtonOnline") + "@1"))
ctrls.append(btn("BtnOffline", 264, 736, "MfaOffline", tag("hmi.Operate.ProdData.ButtonOffline") + "@1"))
ctrls.append(btn("BtnHelp", 512, 736, "MfaHelp"))  # Hilfe = popup; no tag command

body = "\n".join("   " + c for c in ctrls)

xaml = f"""<?xml version="1.0" encoding="utf-8"?>
<!-- Created with PictureDesigner 1.0.3.175-->
<!-- 24.06.2026 15:00:00 -->
<!-- SPG-VM01-KENZO/Schuler -->
<UserControl xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml" xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:d="http://schemas.microsoft.com/expression/blend/2008" xmlns:ui="http://schemas.modernwpf.com/2019" xmlns:sys="clr-namespace:System;assembly=mscorlib" xmlns:converter="clr-namespace:SC.Lib.Gui.Wpf.Converter;assembly=SC.Lib.Gui.Wpf" xmlns:style="clr-namespace:SC.Lib.Gui.Wpf.Style;assembly=SC.Lib.Gui.Wpf" mc:Ignorable="d" d:DesignHeight="500" d:DesignWidth="1000" xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation">
 <UserControl.Resources />
 <BorderSimple Fill="Color_L">
  <Canvas Width="1792" Height="792">
{body}
  </Canvas>
 </BorderSimple>
</UserControl>
"""

txt_lines = "\n".join(f'    <Text key="{k}" value="{v}" />' for k, v in TEXTS.items())
txt = f"""<?xml version="1.0" encoding="utf-8"?>
<Schuler.Core.TextService cultureLCID="0x0407" cultureName="de-DE">
  <Category name="{CAT}">
{txt_lines}
  </Category>
</Schuler.Core.TextService>
"""

with open(OUT_XAML, "w", encoding="utf-8-sig") as f:
    f.write(xaml)
with open(OUT_TXT, "w", encoding="utf-8-sig") as f:
    f.write(txt)
print("wrote", OUT_XAML, "(", len(ctrls), "controls )")
print("wrote", OUT_TXT)
