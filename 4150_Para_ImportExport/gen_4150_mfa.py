#!/usr/bin/env python3
"""Generate 4150_Para_ImportExport_MFA.xaml + its de-DE text file from the
extracted JSON inventory of TIA screen '4150 Para_ImportExport' (recipe
import/export browser with a 20-row list table).

Canvas uses PictureType CustomizeScreen (free size) at 1920x920 so the dense
table/list layout can be placed close to the original TIA coordinates instead
of being squeezed into the Standard 1792x792 canvas.
"""
import os

PAGE = "4150_Para_ImportExport_MFA"
CAT = f"SC.PicD.{PAGE}"
WPF = "clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf"
OUTDIR = r"C:\Users\Schuler\Downloads\tia-to-picd\4150_Para_ImportExport"
OUT_XAML = os.path.join(OUTDIR, PAGE + ".xaml")
OUT_TXT = os.path.join(OUTDIR, "0x0407_de-DE_" + CAT + ".xml")

# SC.Tags2 device-id prefix (mandatory for runtime resolution). No live TIA
# Openness device/connection lookup was available, so this is the default
# from the conversion brief - verify against the real HMI connection name.
PREFIX = "X1_PLC"


def tag(path):
    return f"{PREFIX}.{path}" if PREFIX else path


# --- TextRes catalogue (key -> German value) --------------------------------
TEXTS = {
    "Status": "Status",
    "Busy": "... bin beschäftigt ...",
    "DatasetsLoaded": "Datensätze geladen",
    "DatasetsFiltered": "Datensätze gefiltert :",
    "Side": "Seite :",
    "Frm": "von",
    "StorageLocation": "Ablageort der Datei",
    "ManageAll": "Verwalten aller Datensätze",
    "ManageOne": "Verwalten des Datensatzes",
    "Id": "ID:",
    "Name": "Name:",
    "Comment": "Kommentar:",
    "Date": "Datum:",
    "Export": "Export",
    "Import": "Import",
    "StorageHDD": "Festplatte",
    "StorageUSB": "USB-Stick",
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


def lit(nm, x, y, w, h, text):
    return (f'<TextBlockControl:TextBlockControl x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'Text="{text}" TextVerticalAlignment="Center" xmlns:TextBlockControl="{WPF}" />')


def valtext(nm, x, y, w, h, t, fallback=""):
    """Read-only string IOField -> TextBlockControl bound to a PicDTagBinding."""
    return (f'<TextBlockControl:TextBlockControl x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'Text="{{PicDTagBinding {t},FallbackValue={fallback}}}" TextVerticalAlignment="Center" '
            f'xmlns:TextBlockControl="{WPF}" />')


def vblock(nm, x, y, w, h, t, fallback="0"):
    return (f'<ValueBlockSimple:ValueBlockSimple x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'Value="{{PicDTagBinding {t},FallbackValue={fallback}}}" TextVerticalAlignment="Center" '
            f'xmlns:ValueBlockSimple="{WPF}" />')


def tboxuser(nm, x, y, w, h, t, fallback=""):
    return (f'<TextBoxUserLock:TextBoxUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}" '
            f'Text="{{PicDTagBinding {t},FromHMI={t},FallbackValue={fallback}}}" '
            f'xmlns:TextBoxUserLock="{WPF}" />')


def led(nm, x, y, w, h, t):
    return (f'<VerticalLED:VerticalLED x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'State="{{PicDTagBinding {t},FallbackValue=}}" xmlns:VerticalLED="{WPF}" />')


def btn(nm, x, y, w, h, content, cmdparam=None):
    cmd = (f' Command="{{Binding SetTagCommand}}" CommandParameter="{cmdparam}"' if cmdparam else "")
    content_attr = res(content) if content in TEXTS else content
    return (f'<ButtonUserLock:ButtonUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}" Content="{content_attr}"{cmd} '
            f'xmlns:ButtonUserLock="{WPF}" />')


def btninv(nm, x, y, w, h, cmdparam=None):
    cmd = (f' Command="{{Binding SetTagCommand}}" CommandParameter="{cmdparam}"' if cmdparam else "")
    return (f'<ButtonInvisible:ButtonInvisible x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}"{cmd} '
            f'xmlns:ButtonInvisible="{WPF}" />')


def radio(nm, x, y, w, h, t, group, invert=False, content=""):
    inv = ",InvertBool=true" if invert else ""
    return (f'<RadioButtonUserLock:RadioButtonUserLock x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}" '
            f'IsChecked="{{PicDTagBinding {t},FromHMI={t}{inv}}}" GroupName="{group}" Content="{content}" '
            f'xmlns:RadioButtonUserLock="{WPF}" />')


def rect(nm, x, y, w, h=2):
    return (f'<RectangleSimple:RectangleSimple x:Name="{nm}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'Fill="Color_P" StrokeThickness="1" Stroke="Color_P" xmlns:RectangleSimple="{WPF}" />')


ctrls = []

# --- Layer_0: header labels, filters, counters, storage-path display --------
ctrls.append(lbl("LblStatus", 128, 797, 152, 25, "Status"))
ctrls.append(vblock("ValCounter", 128, 824, 48, 24, tag("RecipeCreate.DataSet.Counter"), "9999"))
ctrls.append(lbl("LblBusy", 552, 808, 200, 41, "Busy", bold=True))
ctrls.append(lbl("LblDatasetsLoaded", 184, 824, 210, 24, "DatasetsLoaded"))
ctrls.append(lbl("LblDatasetsFiltered", 764, 824, 167, 25, "DatasetsFiltered"))
ctrls.append(vblock("ValFiltered", 936, 824, 56, 24, tag("Receipes.Display.if.info.receipeCountFiltered"), "9999"))
ctrls.append(lbl("LblSide", 764, 799, 62, 25, "Side"))
ctrls.append(vblock("ValPageNbr", 850, 800, 56, 24, tag("Receipes.Display.if.info.pageNbr"), "9999"))
ctrls.append(lbl("LblFrm", 904, 799, 38, 25, "Frm"))
ctrls.append(vblock("ValPageCount", 936, 800, 56, 24, tag("Receipes.Display.if.info.pageCount"), "9999"))
ctrls.append(lbl("LblStorageLocation", 1553, 72, 276, 57, "StorageLocation"))
ctrls.append(lbl("LblManageAll", 1553, 448, 300, 25, "ManageAll"))
ctrls.append(valtext("ValHddPath", 1591, 144, 240, 32, tag("rcps_hmiProdDataStorageHDDPath")))
ctrls.append(valtext("ValUsbPath", 1591, 192, 240, 32, tag("rcps_hmiProdDataStorageUSBPath")))
ctrls.append(lbl("LblManageOne", 1553, 264, 220, 25, "ManageOne"))
ctrls.append(vblock("ValIdSelect", 1793, 264, 50, 25, tag("Pd_IdSelectList"), "0"))
ctrls.append(lbl("LblIdSelect", 1768, 264, 35, 25, "Id"))
ctrls.append(lbl("LblName", 232, 64, 100, 25, "Name"))
ctrls.append(lbl("LblComment", 752, 64, 400, 25, "Comment"))
ctrls.append(lbl("LblDate", 1292, 64, 180, 25, "Date"))
ctrls.append(lbl("LblId", 124, 64, 60, 25, "Id"))

# search/filter fields (InOutput string). OnFinishInput->SetBit search trigger
# and Activate->reset cursor can't be reproduced with a plain TextBoxUserLock;
# only the two-way text value is wired here.
ctrls.append(tboxuser("TxtFilterName", 232, 99, 440, 30, tag("Receipes.Display.if.filterName")))
ctrls.append(tboxuser("TxtFilterDesc", 752, 99, 470, 30, tag("Receipes.Display.if.filterDesc")))
ctrls.append(led("LedSearchName", 723, 104, 8, 20, tag("Pd_SearchName")))
ctrls.append(led("LedSearchDesc", 1255, 104, 8, 20, tag("Pd_SearchDescription")))

# Sort direction indicators (LED) + click-to-select buttons. NOTE: the original
# TIA logic resets the other 7 sort bits before setting the chosen one; a
# single ButtonUserLock/SetTagCommand can only set ONE tag, so only the target
# bit is set here - clearing the previous selection needs PLC-side handling.
SORT_COLS = [
    ("Id", "idDesc", 164, "idAsc", 196),
    ("Name", "nameDesc", 683, "nameAsc", 707),
    ("Descr", "descrDesc", 1217, "descrAsc", 1241),
    ("RcpNbr", "rcpNbrDesc", 1427, "rcpNbrAsc", 1451),
]
for col, desc_tag, desc_x, asc_tag, asc_x in SORT_COLS:
    ctrls.append(led(f"LedSort{col}Desc", desc_x, 64, 20, 20, tag(f"Receipes.Display.if.sortBy.{desc_tag}")))
    ctrls.append(led(f"LedSort{col}Asc", asc_x, 64, 20, 20, tag(f"Receipes.Display.if.sortBy.{asc_tag}")))
    ctrls.append(btninv(f"BtnSort{col}Desc", desc_x - 10, 56, 40, 32,
                         tag(f"Receipes.Display.if.sortBy.{desc_tag}") + "@1"))
    ctrls.append(btninv(f"BtnSort{col}Asc", asc_x - 10, 56, 40, 32,
                         tag(f"Receipes.Display.if.sortBy.{asc_tag}") + "@1"))

# --- Layer_1: list navigation arrows + search-active LEDs -------------------
ctrls.append(btn("BtnListTop", 1499, 144, 42, 60, "⏮", tag("Receipes.Display.if.firstPage") + "@1"))
ctrls.append(btn("BtnListUp", 1499, 202, 42, 60, "▲", tag("Receipes.Display.if.prevPage") + "@1"))
ctrls.append(btn("BtnListDown", 1499, 664, 42, 60, "▼", tag("Receipes.Display.if.nextPage") + "@1"))
ctrls.append(btn("BtnListBottom", 1499, 724, 42, 60, "⏭", tag("Receipes.Display.if.lastPage") + "@1"))

# --- Layer_2: Export/Import command faceplates -> ButtonUserLock -----------
ctrls.append(btn("BtnExportSingle", 1558, 306, 122, 46, "Export", tag("hmi.Operate.ProdData.ButtonExportSingle") + "@1"))
ctrls.append(btn("BtnImportSingle", 1558, 370, 122, 46, "Import", tag("hmi.Operate.ProdData.ButtonImportSingle") + "@1"))
ctrls.append(btn("BtnExportAll", 1558, 490, 122, 46, "Export", tag("hmi.Operate.ProdData.ButtonExport") + "@1"))
ctrls.append(btn("BtnImportAll", 1558, 554, 122, 46, "Import", tag("hmi.Operate.ProdData.ButtonImport") + "@1"))

# storage medium selector (radio pair sharing one bool tag)
STORAGE_TAG = tag("hmiProdDataStorageSelection")
ctrls.append(radio("RadioStorageHdd", 1553, 140, 280, 40, STORAGE_TAG, "StorageSelect", invert=True, content=TEXTS["StorageHDD"]))
ctrls.append(radio("RadioStorageUsb", 1553, 190, 280, 40, STORAGE_TAG, "StorageSelect", invert=False, content=TEXTS["StorageUSB"]))

# clear-filter buttons (only clears the text tag; the companion ResetBit of
# the search-active flag needs PLC-side handling / a script action)
ctrls.append(btn("BtnClearFilterName", 718, 99, 30, 30, "X", tag("Receipes.Display.if.filterName") + "@"))
ctrls.append(btn("BtnClearFilterDesc", 1250, 99, 30, 30, "X", tag("Receipes.Display.if.filterDesc") + "@"))

ctrls.append(rect("DivTable", 128, 140, 1715))

# --- Layer_6 + row-select overlay (Layer_30): 20-row recipe list table ------
COL_ID_X, COL_ID_W = 136, 88
COL_NAME_X, COL_NAME_W = 224, 530
COL_DESC_X, COL_DESC_W = 752, 540
COL_DATE_X, COL_DATE_W = 1292, 200
ROW_H = 32
ROW_Y0 = 144

for i in range(1, 21):
    y = ROW_Y0 + (i - 1) * ROW_H
    ctrls.append(vblock(f"ValId{i}", COL_ID_X, y, COL_ID_W, ROW_H, tag(f"Receipes.Display.Receipes[{i}].ID"), "0"))
    ctrls.append(valtext(f"ValName{i}", COL_NAME_X, y, COL_NAME_W, ROW_H, tag(f"Receipes.Display.Receipes[{i}].NAME")))
    ctrls.append(valtext(f"ValDesc{i}", COL_DESC_X, y, COL_DESC_W, ROW_H, tag(f"Receipes.Display.Receipes[{i}].DESC")))
    ctrls.append(valtext(f"ValDate{i}", COL_DATE_X, y, COL_DATE_W, ROW_H, tag(f"Receipes.Display.Receipes[{i}].CHANGED_DATE")))
    # row-select click area (can only set the cursor position tag - the
    # original also calls VBScript vbs_Pd_IdSelect, which has no PicD equivalent)
    ctrls.append(btninv(f"BtnRowSelect{i}", 132, y, 1355, ROW_H, tag("Pd_CursorPosList") + f"@{i}"))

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
