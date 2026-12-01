"""Generator for 1010_PDat_ProdDataList_MFA.xaml
TIA source: 1920x920  →  MFA canvas: 1792x792
Scale: x*=1792/1920=0.9333, y*=792/920=0.8609
"""
import os

PAGE = "1010_PDat_ProdDataList_MFA"
CAT  = f"SC.PicD.{PAGE}"
DEV  = "X1_PLC"
OUT  = r"C:\Users\Schuler\Downloads\1010_PDat_ProdDataList_MFA.xaml"
SC   = "clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf"
I3   = "   "   # 3-space indent (controls inside Canvas)

XS = 1792 / 1920   # x scale
YS = 792  / 920    # y scale

def sx(v): return round(v * XS)
def sy(v): return round(v * YS)

# --- helpers ----------------------------------------------------------------

def tb(name, x, y, w, h, key, fbv):
    """TextBlockControl (non-clickable label)"""
    return (f'{I3}<TextBlockControl:TextBlockControl x:Name="{name}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'Text="{{TextRes  Key={key}, Category={CAT}, BindingFallbackValue={fbv} }}" '
            f'TextVerticalAlignment="Center" xmlns:TextBlockControl="{SC}" />')

def vbs(name, x, y, w, h, tag):
    """ValueBlockSimple (read-only display)"""
    return (f'{I3}<ValueBlockSimple:ValueBlockSimple x:Name="{name}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'Value="{{PicDTagBinding {tag},FallbackValue=}}" '
            f'TextVerticalAlignment="Center" xmlns:ValueBlockSimple="{SC}" />')

def tbx(name, x, y, w, h, tag):
    """TextBoxUserLock (string input)"""
    return (f'{I3}<TextBoxUserLock:TextBoxUserLock x:Name="{name}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}" '
            f'Text="{{PicDTagBinding {tag},FromHMI={tag},FallbackValue=}}" '
            f'xmlns:TextBoxUserLock="{SC}" />')

def btn(name, x, y, w, h, key, fbv, param):
    """ButtonUserLock"""
    return (f'{I3}<ButtonUserLock:ButtonUserLock x:Name="{name}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}" '
            f'Content="{{TextRes  Key={key}, Category={CAT}, BindingFallbackValue={fbv} }}" '
            f'Command="{{Binding SetTagCommand}}" CommandParameter="{param}" '
            f'xmlns:ButtonUserLock="{SC}" />')

def binv(name, x, y, w, h, param):
    """ButtonInvisible (transparent hit area)"""
    return (f'{I3}<ButtonInvisible:ButtonInvisible x:Name="{name}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" Width="{w}" Height="{h}" '
            f'Command="{{Binding SetTagCommand}}" CommandParameter="{param}" '
            f'xmlns:ButtonInvisible="{SC}" />')

def rect(name, x, y, w, h, fill="Color_P"):
    """RectangleSimple divider"""
    return (f'{I3}<RectangleSimple:RectangleSimple x:Name="{name}" Canvas.Left="{x}" Canvas.Top="{y}" '
            f'Panel.ZIndex="1" Visibility="Visible" IsHitTestVisible="False" Width="{w}" Height="{h}" '
            f'Fill="{fill}" StrokeThickness="1" Stroke="{fill}" '
            f'xmlns:RectangleSimple="{SC}" />')

def dd(t):
    """Prefix a HMI-DD tag path."""
    return f"{DEV}.hmi.DD.{t}"

# ---------------------------------------------------------------------------

L = []

# --- XML declaration + PicD comment header
L.append('<?xml version="1.0" encoding="utf-8"?>')
L.append('<!-- Created with PictureDesigner 1.0.3.172-->')
L.append('<!-- 26.06.2026 09:58:00 -->')
L.append('<!-- SRV-HMI/skill -->')

# --- UserControl (fixed root namespaces, default xmlns last)
L.append(
    '<UserControl '
    'xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml" '
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
    'xmlns:d="http://schemas.microsoft.com/expression/blend/2008" '
    'xmlns:ui="http://schemas.modernwpf.com/2019" '
    'xmlns:sys="clr-namespace:System;assembly=mscorlib" '
    'xmlns:converter="clr-namespace:SC.Lib.Gui.Wpf.Converter;assembly=SC.Lib.Gui.Wpf" '
    'xmlns:style="clr-namespace:SC.Lib.Gui.Wpf.Style;assembly=SC.Lib.Gui.Wpf" '
    'mc:Ignorable="d" d:DesignHeight="500" d:DesignWidth="1000" '
    'xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation">'
)
L.append(' <UserControl.Resources />')
L.append(' <BorderSimple Fill="Color_L">')
L.append('  <Canvas Width="1792" Height="792">')

# ── TOP STATUS INFO ROW (TIA y ≈ 13-48) ──────────────────────────────────────
# Registered name display (centre-left)
L.append(tb ("LblRegistered",  sx(891),  sy(27),  sx(110), 24, "LblRegistered",  "Angemeldet"))
L.append(vbs("ValRegName",     sx(1004), sy(24),  sx(524), 28, dd("Die.RegisteredFromHmi.NAME")))
L.append(tb ("LblIdAngem",     sx(1700), sy(16),  sx(95),  22, "LblIdAngem",     "ID-Angem.:"))
L.append(vbs("ValIdAngem",     sx(1794), sy(13),  sx(68),  28, dd("Die.RegisteredFromHmi.ID")))
# ID-Online / ID-Store (right panel top)
L.append(tb ("LblIdOnline",    sx(1532), sy(16),  sx(91),  22, "LblIdOnline",    "ID-Online:"))
L.append(vbs("ValIdOnline",    sx(1618), sy(13),  sx(68),  28, dd("Pd_If_IdOnline")))
L.append(tb ("LblIdStore",     sx(1532), sy(49),  sx(91),  22, "LblIdStore",     "ID-Store:"))
L.append(vbs("ValIdStore",     sx(1618), sy(46),  sx(67),  28, dd("Pd_If_IdStore")))

# ── COLUMN HEADERS + DIVIDER (TIA y = 64-78) ─────────────────────────────────
L.append(tb ("HdrId",    sx(124), sy(64), sx(60),  24, "HdrId",   "ID:"))
L.append(tb ("HdrName",  sx(232), sy(64), sx(440), 24, "HdrName", "Name:"))
L.append(tb ("HdrDesc",  sx(752), sy(64), sx(400), 24, "HdrDesc", "Kommentar:"))
L.append(tb ("HdrDate",  sx(1292),sy(64), sx(180), 24, "HdrDate", "Datum:"))
L.append(rect("DivHeader", sx(124), sy(90), sx(1370), 4))

# ── MANAGE GROUP HEADER (TIA y = 80) ─────────────────────────────────────────
L.append(tb ("LblManage",     sx(1578), sy(80), sx(188), 22, "LblManage",    "Verwalten:"))
L.append(tb ("LblManageId",   sx(1769), sy(80), sx(35),  22, "LblManageId",  "ID:"))
L.append(vbs("ValManageId",   sx(1794), sy(80), sx(50),  22, dd("Pd_IdSelectList")))

# ── FILTER INPUTS + CLEAR BUTTONS (TIA y = 99) ───────────────────────────────
L.append(tbx("InFilterName",  sx(232), sy(99), sx(440), 28, dd("Receipes.Display.if.filterName")))
L.append(btn("BtnClearName",  sx(683), sy(99), sx(30),  28, "BtnClearName", "X",
             "Receipes.Display.if.filterName@"))
L.append(tbx("InFilterDesc",  sx(752), sy(99), sx(470), 28, dd("Receipes.Display.if.filterDesc")))
L.append(btn("BtnClearDesc",  sx(1233),sy(99), sx(30),  28, "BtnClearDesc", "X",
             "Receipes.Display.if.filterDesc@"))

# ── MANAGE BUTTONS — right panel (Layer_2, TIA x=1584/1728) ──────────────────
_X1 = sx(1584)   # left column  ≈ 1478
_X2 = sx(1728)   # right column ≈ 1613
_BH = 40         # button height (px) — comfortable touch target

L.append(btn("BtnLoad",     _X1, sy(112), sx(122), _BH, "BtnLoad",     "Laden",
             "hmi.Operate.ProdData.ButtonLoad@1"))
L.append(btn("BtnRename",   _X2, sy(112), sx(133), _BH, "BtnRename",   "Neuer Name",
             "hmi.Operate.ProdData.ButtonRename@1"))
L.append(btn("BtnRegister", _X1, sy(168), sx(122), _BH, "BtnRegister", "Anmelden",
             "hmi.Operate.ProdData.ButtonRegister@1"))
L.append(btn("BtnSaveAs",   _X2, sy(168), sx(133), _BH, "BtnSaveAs",   "Speichern als",
             "hmi.Operate.ProdData.ButtonSaveAs@1"))
L.append(btn("BtnDelete",   _X1, sy(248), sx(122), _BH, "BtnDelete",   "Löschen",
             "hmi.Operate.ProdData.ButtonDelete@1"))
L.append(btn("BtnSave",     _X1, sy(376), sx(122), _BH, "BtnSave",     "Speichern",
             "hmi.Operate.ProdData.ButtonSave@1"))

# Manage Fct. Save label + ID (TIA y=344)
L.append(tb ("LblManageFctSave",   sx(1578), sy(344), sx(188), 22,
             "LblManageFctSave",   "Verwalten Fkt. Speichern:"))
L.append(tb ("LblManageFctSaveId", sx(1769), sy(344), sx(35),  22,
             "LblManageFctSaveId", "ID:"))
L.append(vbs("ValManageFctSaveId", sx(1794), sy(344), sx(50),  22,
             dd("Pd_If_IdStore")))

# ── SCROLL ARROWS (TIA x ≈ 1499-1540, invisible buttons) ─────────────────────
_SX = sx(1499)   # ≈ 1399
_SW = sx(42)     # ≈ 39 → use 40
_SH = sx(58)     # ≈ 54

L.append(btn("BtnListFirst", _SX, sy(144), _SW, _SH, "BtnListFirst", "Anfang",
             "Receipes.Display.if.firstPage@1"))
L.append(btn("BtnListUp",    _SX, sy(202), _SW, _SH, "BtnListUp",    "Zurueck",
             "Receipes.Display.if.prevPage@1"))
L.append(btn("BtnListDown",  _SX, sy(666), _SW, _SH, "BtnListDown",  "Weiter",
             "Receipes.Display.if.nextPage@1"))
L.append(btn("BtnListLast",  _SX, sy(724), _SW, _SH, "BtnListLast",  "Ende",
             "Receipes.Display.if.lastPage@1"))

# ── DATA TABLE — 20 rows (TIA y = 144 + 32*(i-1), Layer_6) ───────────────────
#   Columns (TIA):  ID x=136 w=88 | NAME x=224 w=530 | DESC x=752 w=540 | DATE x=1292 w=200
#   Row-select invisible overlay spans full row width
_RH = 30  # row height

for i in range(1, 21):
    ry   = sy(144 + 32 * (i - 1))
    rcp  = f"Receipes.Display.Receipes[{i}]"
    L.append(vbs(f"Id{i}",   sx(136),  ry, sx(88),  _RH, dd(f"{rcp}.ID")))
    L.append(vbs(f"Name{i}", sx(224),  ry, sx(530), _RH, dd(f"{rcp}.NAME")))
    L.append(vbs(f"Desc{i}", sx(752),  ry, sx(540), _RH, dd(f"{rcp}.DESC")))
    L.append(vbs(f"Date{i}", sx(1292), ry, sx(200), _RH, dd(f"{rcp}.CHANGED_DATE")))
    # invisible full-row selector → sets cursor position (1-indexed)
    L.append(binv(f"SelRow{i}", sx(136), ry, sx(1357), _RH, f"Pd_CursorPosList@{i}"))

# ── BOTTOM STATUS BAR (TIA y = 797-825) ──────────────────────────────────────
L.append(tb ("LblStatus",     sx(128),  sy(797), sx(152), 22, "LblStatus",     "Status"))
L.append(vbs("ValDsLoaded",   sx(128),  sy(824), sx(56),  22, dd("RecipeCreate.DataSet.Counter")))
L.append(tb ("LblDsLoaded",   sx(184),  sy(824), sx(242), 22, "LblDsLoaded",   "Datensätze geladen"))
L.append(tb ("LblBusy",       sx(552),  sy(808), sx(200), 34, "LblBusy",       "... bin beschäftigt ..."))
L.append(tb ("LblPage",       sx(764),  sy(799), sx(62),  22, "LblPage",       "Seite :"))
L.append(vbs("ValPageNr",     sx(850),  sy(800), sx(56),  22, dd("Receipes.Display.if.info.pageNbr")))
L.append(tb ("LblPageVon",    sx(904),  sy(799), sx(38),  22, "LblPageVon",    "von"))
L.append(vbs("ValPageCount",  sx(936),  sy(800), sx(56),  22, dd("Receipes.Display.if.info.pageCount")))
L.append(tb ("LblDsFiltered", sx(764),  sy(824), sx(167), 22, "LblDsFiltered", "Datensätze gefiltert :"))
L.append(vbs("ValDsFiltered", sx(936),  sy(824), sx(56),  22,
             dd("Receipes.Display.if.info.receipeCountFiltered")))

# ── MFA COMMAND BUTTON BAR — Online / Offline (TIA y = 769-846) ──────────────
L.append(tb ("LblOnlineOffline", sx(1584), sy(769), sx(276), 22,
             "LblOnlineOffline", "Online - Offline"))
L.append(btn("BtnOnline",  sx(1592), sy(800), sx(122), _BH, "BtnOnline",  "Online",
             "hmi.Operate.ProdData.ButtonOnline@1"))
L.append(btn("BtnOffline", sx(1728), sy(800), sx(122), _BH, "BtnOffline", "Offline",
             "hmi.Operate.ProdData.ButtonOffline@1"))

# ── CLOSE ────────────────────────────────────────────────────────────────────
L.append('  </Canvas>')
L.append(' </BorderSimple>')
L.append('</UserControl>')

# Write (no BOM — stamp_bom.py will add one)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")

print(f"Written: {OUT}  ({os.path.getsize(OUT):,} bytes)")
