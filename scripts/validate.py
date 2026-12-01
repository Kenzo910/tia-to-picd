#!/usr/bin/env python3
"""Validate a Schuler PictureDesigner HMI XAML file (SPACE).

Checks structure, namespaces, attribute hygiene, property-name traps,
grid alignment, binding syntax and encoding (exactly one UTF-8 BOM).
Also prints runtime-resolution NOTES (device-id prefix, TextRes import)
that are not XAML errors but are the usual reason a valid page shows no
data / placeholder text once deployed.

Usage: python validate.py <file.xaml> [more.xaml ...]
Exit code 0 = no errors (warnings allowed), 1 = errors found.
"""
import re
import sys
import xml.etree.ElementTree as ET

PRES = "http://schemas.microsoft.com/winfx/2006/xaml/presentation"

WPF = "clr-namespace:SC.Lib.Gui.Wpf;assembly=SC.Lib.Gui.Wpf"
SAFE = "clr-namespace:SC.Lib.Gui.Wpf.SafetyElements;assembly=SC.Lib.Gui.Wpf"
HYD = "clr-namespace:SC.Lib.Gui.Wpf.HydElements;assembly=SC.Lib.Gui.Wpf"
MFA = "clr-namespace:SC.Mfa.Client.UserControls;assembly=SC.Mfa.Client"
PDAT = "clr-namespace:SC.PDat.Client.Gui.Desktop;assembly=SC.PDat.Client"
PICDRT = "clr-namespace:SC.PicDRT.Client.Gui.Desktop.Controls;assembly=SC.PicDRT.Client"
SYS_CTRL = "clr-namespace:System.Windows.Controls;assembly=PresentationFramework"
VLOG = "clr-namespace:SC.VLog.Client.Client.Gui.Desktop;assembly=SC.VLog.Client"
SYN_POP = "clr-namespace:SC.Syn.Client.MVVM.Desktop;assembly=SC.Syn.Client"
SYN_CTL = "clr-namespace:SC.Syn.Client;assembly=SC.Syn.Client"
S7G = "clr-namespace:SC.S7G.Client.ClientControls.MVVM;assembly=SC.S7G.Client"
MADA = "clr-namespace:SC.MaDa.Client.Gui.Desktop;assembly=SC.MaDa.Client"

_WPF_CONTROLS = (
    "TextBlockControl TextBlockDebug ValueBlockSimple ValueBoxUserLock GaugeSimple "
    "BarGraphSimple AngleChart AngularPosition AngularPositionCompact VerticalLED "
    "VerticalLEDBool StateGauge StateGaugeLarge SystemStatus ProgressbarGoodBad Boller "
    "ButtonInvisible ButtonUserLock ButtonLedUserLock CheckBoxUserLock RadioButtonUserLock "
    "ComboBoxUserLock TextBoxUserLock EllipseSimple RectangleSimple LineSimple ImageSimple "
    "ImageListSimple LineMarker PicDTabControl"
).split()

CONTROL_NS = {c: WPF for c in _WPF_CONTROLS}
CONTROL_NS.update({
    "EmergencyStop": SAFE, "BeltStop": SAFE, "LiftGate": SAFE, "Lock": SAFE,
    "MachineZone": SAFE, "PhotoElectricSensorLightBarrier": SAFE, "SafePosition": SAFE,
    "SafetyGate": SAFE, "SafetyQuit": SAFE, "SafetySwitch": SAFE, "ScanningArea": SAFE,
    "ToolingChangingStation": SAFE, "TwoHandConsole": SAFE,
    "Filter": HYD, "FlowSensor": HYD, "HorizontalValve": HYD, "VerticalValve": HYD,
    "PropValve": HYD, "Motor": HYD, "PressureSensor": HYD, "PressureSwitch": HYD,
    "TemperatureSensor": HYD,
    "UcFunctionButton": MFA, "UcGroupTextBlock": MFA, "UcMfaButtons": MFA,
    "UcModeButton": MFA, "UcOptionButton": MFA,
    "PDatCheckbox": PDAT, "PDatComboBox": PDAT, "PDatTextBox": PDAT,
    "PDatValueBox": PDAT, "PDatVerificationControl": PDAT,
    "PDatPortableStrap": PICDRT, "ButtonPdfDialog": PICDRT, "TextBlockTextListControl": PICDRT,
    "ContentControl": SYS_CTRL,
    "UcValueLogClientSmall": VLOG, "UcValueLogClientBig": VLOG,
    "UcSynPopup": SYN_POP, "UcSynopticControl": SYN_CTL,
    "UcGraphOverview": S7G, "UcGraphOverviewReduced": S7G,
    "MaDaListDialogButton": MADA,
})

# MFA controls resolve against a runtime config (SC.Mfa.<Component>.Config); flag them.
_MFA_CONTROLS = {"UcFunctionButton", "UcGroupTextBlock", "UcMfaButtons",
                 "UcModeButton", "UcOptionButton"}

REQUIRED_ROOT_NS = [
    'xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"',
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"',
    'xmlns:d="http://schemas.microsoft.com/expression/blend/2008"',
    'xmlns:converter="clr-namespace:SC.Lib.Gui.Wpf.Converter;assembly=SC.Lib.Gui.Wpf"',
    'xmlns:style="clr-namespace:SC.Lib.Gui.Wpf.Style;assembly=SC.Lib.Gui.Wpf"',
    'xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"',
]

_SYS_PREFIXES = {"x", "d", "mc", "sys", "ui", "converter", "style"}
BOM = b"\xef\xbb\xbf"


def validate(path):
    errors, warnings, notes = [], [], []
    with open(path, "rb") as f:
        raw = f.read()

    # --- encoding / BOM (exactly one) ---
    if not raw.startswith(BOM):
        warnings.append("File has no UTF-8 BOM (PictureDesigner writes one).")
    elif raw[3:6] == BOM:
        errors.append(
            "File starts with TWO UTF-8 BOMs (ef bb bf ef bb bf). PictureDesigner's "
            "XamlImport throws 'Ungueltige Daten auf Stammebene. Zeile 1, Position 1.' "
            "Re-stamp with exactly one BOM: decode with utf-8-sig (strips an existing BOM) "
            "BEFORE writing utf-8-sig, or run scripts/stamp_bom.py.")

    text = raw.decode("utf-8-sig")

    if "Created with PictureDesigner" not in text:
        warnings.append("Missing 'Created with PictureDesigner' header comment.")

    for ns in REQUIRED_ROOT_NS:
        if ns not in text:
            errors.append(f"Root namespace declaration missing: {ns}")

    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        errors.append(f"XML is not well-formed: {e} "
                      "(angle brackets '<'/'>' and literal double-quotes are not allowed "
                      "inside attribute values - strip TIA's wrapping quotes from tag names).")
        return errors, warnings, notes

    if root.tag != f"{{{PRES}}}UserControl":
        errors.append(f"Root element should be UserControl, found {root.tag}")

    if "<BorderSimple" not in text and "<DtBorder" not in text:
        errors.append("Missing outer container (<BorderSimple> for SPACE, <DtBorder> for Desktop).")
    is_dialog = "<DialogBorder" in text or "DialogBorder.DialogSize" in text

    canvas = None
    for el in root.iter():
        if el.tag.split("}")[-1] == "Canvas":
            canvas = el
            break
    if canvas is None:
        errors.append("No <Canvas> found inside the page.")
    else:
        for dim in ("Width", "Height"):
            v = canvas.get(dim)
            if v is None and not is_dialog:
                warnings.append(f"Canvas has no {dim} (expected for non-dialog PictureTypes).")
            elif v and v.lstrip("-").isdigit() and int(v) % 8 != 0:
                warnings.append(f"Canvas {dim}={v} is not a multiple of 8.")

    saw_mfa = False
    for m in re.finditer(r"<([A-Za-z0-9_]+):([A-Za-z0-9_]+)\b([^>]*?)/?>", text):
        prefix, ctrl, attrs = m.group(1), m.group(2), m.group(3)
        if "." in ctrl:  # attached-property sub-node like <Prefix:Control.Property>
            continue
        if prefix == ctrl:  # the editor's control convention
            if f"xmlns:{prefix}=" not in attrs:
                errors.append(f"<{prefix}:{ctrl}> is missing its inline xmlns:{prefix} declaration.")
            if ctrl in CONTROL_NS:
                expected = CONTROL_NS[ctrl]
                if f"xmlns:{prefix}=" in attrs and expected not in attrs:
                    errors.append(f"<{prefix}:{ctrl}> has a wrong namespace; expected {expected}.")
                if "Visibility=" not in attrs:
                    warnings.append(f"<{prefix}:{ctrl}> has no Visibility attribute (always written by the editor).")
                if ctrl in ("VerticalLED", "VerticalLEDBool") and "State=" not in attrs:
                    warnings.append(f"<{prefix}:{ctrl}> should bind 'State' (not Value).")
                if ctrl in ("AngularPosition", "AngularPositionCompact") and "Angle=" not in attrs:
                    warnings.append(f"<{prefix}:{ctrl}> should bind 'Angle' (not Value).")
                if ctrl == "UcMfaButtons" and 'MfaProperties.InitForPicD="true"' not in attrs:
                    warnings.append("<UcMfaButtons> must carry MfaProperties.InitForPicD=\"true\".")
                if ctrl in _MFA_CONTROLS:
                    saw_mfa = True
        for attr in ("Canvas.Left", "Canvas.Top", "Width", "Height"):
            am = re.search(rf'\b{re.escape(attr)}="(-?\d+)"', attrs)
            if am and int(am.group(1)) % 8 != 0:
                warnings.append(f"<{prefix}:{ctrl}> {attr}={am.group(1)} not on 8 px grid.")

    if "{TextRes " in text and "{TextRes  Key=" not in text and "{TextRes  " not in text:
        warnings.append("TextRes should have exactly two spaces after 'TextRes'.")
    # NOTE: the live editor itself writes a space after the first comma in a PicDTagBinding
    # (e.g. '{PicDTagBinding tag, FromHMI=...}'), so spacing after commas is NOT flagged.
    for tm in re.finditer(r"\{TextRes[^}]*", text):
        if "Category=SC.PicD." not in tm.group(0):
            warnings.append("A TextRes binding is missing 'Category=SC.PicD.<Page>'.")
            break
    # markup-extension value with an unquoted separator (',' or '=') => the page fails to load.
    # ',' is read as an argument separator ("Unerwartetes Token ... MarkupExtension");
    # '=' is read as the start of a new property assignment, so the text after it becomes a
    # malformed property name ("Der falsch formatierte Eigenschaftsname ... kann nicht
    # analysiert werden"). Either must be single-quoted.
    _seen_fbv = set()
    for tm in re.finditer(r"BindingFallbackValue=([^}]*?)\s*\}", text):
        v = tm.group(1)
        quoted = v.startswith("'") and v.endswith("'")
        bad = [c for c in (",", "=") if c in v]
        if bad and not quoted and v not in _seen_fbv:
            _seen_fbv.add(v)
            chars = " and ".join(repr(c) for c in bad)
            errors.append(f"BindingFallbackValue {v!r} contains {chars} but isn't single-quoted. In a "
                          "markup extension ',' separates arguments and '=' starts a property "
                          "assignment, so the page fails to load (a ',' gives \"Unerwartetes Token ... "
                          "MarkupExtension\"; an '=' gives \"Der falsch formatierte Eigenschaftsname "
                          "... kann nicht analysiert werden\"). Wrap it: BindingFallbackValue='a = 0'.")

    # --- tag device-id prefix (the #1 'page valid but no data' cause) ---
    for tm in re.finditer(r"\{PicDTagBinding\s+([^,}]+)", text):
        first = re.split(r"[.\[]", tm.group(1).strip(), maxsplit=1)[0]
        if first == "hmi":
            warnings.append(
                "PicDTagBinding path starts with 'hmi.' - that is TIA's HMI-internal namespace. "
                "SPACE/SC.Tags2 resolves a tag by its first segment (device id), so an 'hmi.' path "
                "(or any unqualified TIA name) is NameUnresolved at runtime. Prefix with a configured "
                "device id (HMI connection, e.g. X0_PLC.…) or the component placeholder '#.…'.")
            break

    # --- runtime-resolution reminders (not XAML errors) ---
    if "{PicDTagBinding" in text:
        notes.append("Every PicDTagBinding path must start with a configured SC.Tags2 device id "
                     "(HMI connection name, e.g. X0_PLC.…) or '#.…'; otherwise -> NameUnresolved.")
    if "{TextRes " in text:
        cm = re.search(r"Category=(SC\.PicD\.[^,}\s]+)", text)
        cat = cm.group(1) if cm else "SC.PicD.<Page>"
        notes.append(f"Companion text file MUST be named '0x0407_de-DE_{cat}.xml' = '0x0407_de-DE_' + "
                     "the Category verbatim (KEEP THE DOTS) + '.xml', so the file name and the "
                     "<Category name> are the same string. Do NOT convert the dots to underscores.")
        notes.append("Until that file is imported into the project text service and redeployed, "
                     "TextRes labels render as the literal '#Category:Key#' placeholder "
                     "(BindingFallbackValue only shows in the editor).")
    if saw_mfa:
        notes.append("MFA controls (UcFunctionButton/UcMfaButtons/…) need a runtime MFA config "
                     "(SC.Mfa.<Component>.Config) or they render 'SC.Mfa.<comp>.Config is missing'. "
                     "For plain command actions use ButtonUserLock + SetTagCommand instead.")

    return errors, warnings, notes


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate.py <file.xaml> [...]")
        sys.exit(2)
    any_errors = False
    for path in sys.argv[1:]:
        errors, warnings, notes = validate(path)
        print(f"\n=== {path} ===")
        if not errors and not warnings:
            print("OK - no errors." + ("" if not notes else " (see runtime notes below)"))
        for w in warnings:
            print(f"  WARNING: {w}")
        for e in errors:
            print(f"  ERROR:   {e}")
        for n in notes:
            print(f"  NOTE:    {n}")
        if errors:
            any_errors = True
    print()
    sys.exit(1 if any_errors else 0)


if __name__ == "__main__":
    main()
