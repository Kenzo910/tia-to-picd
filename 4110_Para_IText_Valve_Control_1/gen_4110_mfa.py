#!/usr/bin/env python3
"""Generate 4110_Para_IText_Valve_Control_1_MFA.xaml + its de-DE text file from
the extracted JSON inventory of TIA screen '4110 Para IText Valve Control 1'
(a 3-column x 24-row valve-text/parameter table: 72 valves total, each row
with a fault-select checkbox, a release-select checkbox, a short BMK text
field and a long descriptive text field).

Canvas uses PictureType CustomizeScreen (free size) at 1920x920 so the dense
table layout can be placed close to the original TIA coordinates instead of
being squeezed into the Standard 1792x792 canvas.
"""
import os

PAGE = "4110_Para_IText_Valve_Control_1_MFA"
CAT = f"SC.PicD.{PAGE}"
WPF = "clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf"
OUTDIR = r"C:\Users\Schuler\Downloads\tia-to-picd\4110_Para_IText_Valve_Control_1"
OUT_XAML = os.path.join(OUTDIR, PAGE + ".xaml")
OUT_TXT = os.path.join(OUTDIR, "0x0407_de-DE_" + CAT + ".xml")

# SC.Tags2 device-id prefix (mandatory for runtime resolution). No live TIA
# Openness device/connection lookup was available for this conversion, so
# this defaults to X1_PLC as in sibling screens - verify against the real
# HMI connection name before import.
PREFIX = "X1_PLC"


def tag(path):
    return f"{PREFIX}.{path}" if PREFIX else path


# --- TextRes catalogue (key -> German value) --------------------------------
TEXTS = {
    "PageTitle": "Ventilkontrolle",
    "NavHome": "MD Grundbild",
    "FooterMgmt": "Parameterverwaltung",
    "WarnFailsafe": "Ventil hängt an einem Failsafeausgang",
    "WarnPmOff": "Ventilspannung wird von einem PM abgeschaltet",
    "Save": "Speichern",
    "SaveHint": "Bitte nicht vergessen!",
    "Load": "Laden",
}


def q(v):
    return f"'{v}'" if any(c in v for c in ",=}") else v


def res(key):
    return f"{{TextRes  Key={key}, Category={CAT}, BindingFallbackValue={q(TEXTS[key])} }}"


def lbl(nm, x, y, w, h, key, size=19, bold=False):
    return (f'<TextBlockControl:TextBlockControl x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'Text="{res(key)}" TextVerticalAlignment="Center" '
            f'xmlns:TextBlockControl="{WPF}" />')


def btn(nm, x, y, w, h, key, cmdparam=None):
    cmd = (f' Command="{{Binding SetTagCommand}}" CommandParameter="{cmdparam}"' if cmdparam else "")
    return (f'<ButtonUserLock:ButtonUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}" Content="{res(key)}"{cmd} '
            f'xmlns:ButtonUserLock="{WPF}" />')


def chk(nm, x, y, w, h, t):
    return (f'<CheckBoxUserLock:CheckBoxUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}" Content="" '
            f'IsChecked="{{PicDTagBinding {t},FromHMI={t},FallbackValue=}}" '
            f'xmlns:CheckBoxUserLock="{WPF}" />')


def tboxuser(nm, x, y, w, h, t, fallback=""):
    return (f'<TextBoxUserLock:TextBoxUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}" '
            f'Text="{{PicDTagBinding {t},FromHMI={t},FallbackValue={fallback}}}" '
            f'xmlns:TextBoxUserLock="{WPF}" />')


def rect(nm, x, y, w, h=2):
    return (f'<RectangleSimple:RectangleSimple x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'Fill="Color_P" StrokeThickness="1" Stroke="Color_P" xmlns:RectangleSimple="{WPF}" />')


ctrls = []

# --- Header / navigation / footer -------------------------------------------
ctrls.append(lbl("LblPageTitle", 64, 32, 348, 40, "PageTitle", size=19, bold=True))
ctrls.append(btn("BtnNavHome", 272, 32, 200, 34, "NavHome"))
ctrls.append(lbl("LblFooterMgmt", 1568, 768, 276, 25, "FooterMgmt"))

# warning notes under column 1 and column 2 (no matching note under column 3
# in the original screen)
ctrls.append(lbl("LblWarnPmOffCol1", 164, 768, 484, 56, "WarnPmOff", bold=True))
ctrls.append(lbl("LblWarnFailsafeCol1", 164, 816, 484, 32, "WarnFailsafe", bold=True))
ctrls.append(lbl("LblWarnPmOffCol2", 764, 768, 484, 56, "WarnPmOff", bold=True))
ctrls.append(lbl("LblWarnFailsafeCol2", 764, 816, 500, 32, "WarnFailsafe", bold=True))

# Load / Save command buttons (bottom-right)
ctrls.append(btn("BtnLoad", 1576, 800, 122, 46, "Load", tag("hmi_Operate_Settings_ButtonLoad") + "@1"))
ctrls.append(btn("BtnSave", 1712, 800, 122, 46, "Save", tag("hmi_Operate_Settings_ButtonSave") + "@1"))
ctrls.append(lbl("LblSaveHint", 1272, 808, 272, 30, "SaveHint", bold=True))

# --- 3-column x 24-row valve-text table --------------------------------------
# column layout: RF-checkbox, RFS-checkbox, BMK text (16 chars), T text (60 chars)
COLUMNS = [
    dict(col=1, x_rf=72, x_rfs=104, x_bmk=136, x_t=296, w_bmk=152, w_t=352),
    dict(col=2, x_rf=672, x_rfs=704, x_bmk=736, x_t=896, w_bmk=152, w_t=352),
    dict(col=3, x_rf=1272, x_rfs=1304, x_bmk=1336, x_t=1496, w_bmk=152, w_t=352),
]
ROW_YS = [72, 100, 128, 156, 184, 212, 240, 268, 304, 332, 360, 388, 416, 444,
          472, 500, 536, 564, 592, 620, 648, 676, 704, 732]
ROW_H = 24

for c in COLUMNS:
    col = c["col"]
    for r, y in enumerate(ROW_YS, start=1):
        ctrls.append(chk(f"ChkRF_{col}_{r}", c["x_rf"], y, 24, ROW_H, tag(f"VK_RF_{col}_{r}")))
        ctrls.append(chk(f"ChkRFS_{col}_{r}", c["x_rfs"], y, 24, ROW_H, tag(f"VK_RFS_{col}_{r}")))
        ctrls.append(tboxuser(f"TxtBmk_{col}_{r}", c["x_bmk"], y, c["w_bmk"], ROW_H, tag(f"VK_BMK_{col}_{r}")))
        ctrls.append(tboxuser(f"TxtT_{col}_{r}", c["x_t"], y, c["w_t"], ROW_H, tag(f"VK_T_{col}_{r}")))

ctrls.append(rect("DivHeader", 64, 66, 1728))

body = "\n".join("   " + c for c in ctrls)

xaml = f"""<?xml version="1.0" encoding="utf-8"?>
<!-- Created with PictureDesigner 1.0.3.172-->
<!-- 02.07.2026 13:00:00 -->
<!-- SPG-VM01-KENZO/Schuler -->
<UserControl xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml" xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:d="http://schemas.microsoft.com/expression/blend/2008" xmlns:ui="http://schemas.modernwpf.com/2019" xmlns:sys="clr-namespace:System;assembly=mscorlib" xmlns:converter="clr-namespace:SC.Lib.Gui.Wpf.Converter;assembly=SC.Lib.Gui.Wpf" xmlns:style="clr-namespace:SC.Lib.Gui.Wpf.Style;assembly=SC.Lib.Gui.Wpf" mc:Ignorable="d" d:DesignHeight="500" d:DesignWidth="1000" xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation">
 <UserControl.Resources />
 <BorderSimple Fill="Color_L">
  <Canvas Width="1920" Height="920">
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
