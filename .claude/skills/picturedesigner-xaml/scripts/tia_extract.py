#!/usr/bin/env python3
"""tia_extract.py - extract a clean JSON inventory from a TIA Portal HMI screen export.

Turns a verbose Siemens TIA Portal `Hmi.Screen.Screen` XML export into a compact,
deterministic JSON inventory of the *visible screen items* only: geometry, multilingual
text, tag bindings (with which property each drives), value formats, button actions and
faceplate interface tags. The noise (VBScripts internals, fonts, colours, animations'
range tables, help texts, empty layers) is dropped.

This is a one-way reader: it never modifies the input file.

Usage:
    python tia_extract.py 1020.xml
    python tia_extract.py 1020.xml -o 1020.json --visible-only --skip-decor

Output JSON shape:
    {
      "source": "1020.xml",
      "screen": {"name","number","width","height","activeLayer"},
      "layers": [{"name","index","visible","visibleES","itemCount"}],
      "items":  [{"layer","kind","name","x","y","w","h","mode","format",
                  "text":{de,en,es,...}, "tags":{property:tagname},
                  "min","max","pictureList","faceplate","events","font"}]
    }

Tag names: TIA wraps symbolic names in double-quotes (e.g. "hmi.DD.Slide.posTdc").
Those wrapping quotes are TIA delimiters, not part of the name, and break XAML attributes
downstream, so they are stripped here; the dotted path is kept verbatim.

The extracted tag names are TIA-namespace names (e.g. hmi.*, <DB>.*) WITHOUT a SPACE
device-id prefix. Before they resolve in SC.Tags2 at runtime they must be prefixed with
a configured device id (HMI connection, e.g. X0_PLC.…) or the component placeholder '#.…'.
See references/tia-conversion.md.
"""
import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

# Item element local-names we treat as visible screen items.
ITEM_KINDS = {
    "TextField", "IOField", "GraphicIOField", "Bar", "Button",
    "Line", "Circle", "Rectangle", "Polyline", "Ellipse",
    "GraphicView", "FaceplateInstance", "Polygon",
}
DECOR_KINDS = {"Line", "Circle", "Polyline", "Ellipse", "Polygon", "Rectangle"}
TEXT_ROLES = {"Text", "TextOn", "TextOff"}  # MultilingualText CompositionName roles to keep


def ln(tag):
    """Local name of an element tag, namespace-agnostic."""
    return tag.split("}")[-1]


def screen_kind(tag):
    """Return 'TextField' for 'Hmi.Screen.TextField', else None."""
    name = ln(tag)
    if name.startswith("Hmi.Screen."):
        return name[len("Hmi.Screen."):]
    return None


def comp(el):
    return el.get("CompositionName")


def own_attrs(el):
    """Dict of the element's OWN <AttributeList> scalar children (not descendants')."""
    out = {}
    al = None
    for c in el:
        if ln(c.tag) == "AttributeList":
            al = c
            break
    if al is None:
        return out
    for c in al:
        out[ln(c.tag)] = (c.text or "").strip()
    return out


def own_objectlist(el):
    for c in el:
        if ln(c.tag) == "ObjectList":
            return c
    return None


def to_int(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def to_num(v):
    if v is None or v == "":
        return None
    try:
        f = float(v)
        return int(f) if f.is_integer() else f
    except ValueError:
        return v


_TAGSTRIP = re.compile(r"<[^>]+>")


def text_value(text_el):
    """Inner human text of a <Text> element: handles nested <body><p>..</p> and escaped html."""
    if text_el is None:
        return ""
    ps = [p for p in text_el.iter() if ln(p.tag) == "p"]
    if ps:
        return "\n".join("".join(p.itertext()).strip() for p in ps).strip()
    inner = "".join(text_el.itertext()).strip()
    if not inner and text_el.text:
        inner = text_el.text.strip()
    if "<" in inner or "&lt;" in inner:  # escaped html fallback
        inner = _TAGSTRIP.sub("", inner.replace("&lt;", "<").replace("&gt;", ">")).strip()
    return inner


def multilingual(ml_el):
    """{culture: text} for a <MultilingualText> element."""
    out = {}
    for item in ml_el.iter():
        if ln(item.tag) != "MultilingualTextItem":
            continue
        a = own_attrs(item)
        culture = a.get("Culture")
        if not culture:
            continue
        txt_el = None
        for al in item:
            if ln(al.tag) == "AttributeList":
                for c in al:
                    if ln(c.tag) == "Text":
                        txt_el = c
        val = text_value(txt_el)
        if val:
            out[culture] = val
    return out


def short_culture(d):
    """Map {'de-DE':..,'en-US':..,'es-MX':..} -> {'de':..,'en':..,'es':..} (keep full if unknown)."""
    out = {}
    for k, v in d.items():
        out[k.split("-")[0]] = v
    return out


def strip_tag_quotes(name):
    if name is None:
        return None
    return name.replace('"', "").strip()


def dynamic_tag(el):
    """Tag <Name> from a <Hmi.Dynamic.TagConnectionDynamic> under el (first found)."""
    for d in el.iter():
        if ln(d.tag).endswith("TagConnectionDynamic"):
            for link in d.iter():
                if ln(link.tag) == "Tag":
                    nm = link.find("Name")
                    if nm is not None:
                        return strip_tag_quotes(nm.text)
    return None


def first_linklist_name(el, kinds=("Tag", "Value")):
    """First <Name> under a direct LinkList of el for the given link element kinds."""
    for c in el:
        if ln(c.tag) != "LinkList":
            continue
        for link in c:
            if ln(link.tag) in kinds:
                nm = link.find("Name")
                if nm is not None:
                    return nm.text
    return None


def parse_events(el):
    """Compact list of events: [{on, calls:[{fn,type,params}]}] for this item only."""
    events = []
    ol = own_objectlist(el)
    if ol is None:
        return events
    for ev in ol:
        if ln(ev.tag) != "Hmi.Event.Event":
            continue
        on = own_attrs(ev).get("Name", "?")
        calls = []
        for entry in ev.iter():
            if not ln(entry.tag).endswith("FunctionListEntry"):
                continue
            ea = own_attrs(entry)
            fn = {"fn": ea.get("Name"), "type": ea.get("Type")}
            params = {}
            entry_ol = own_objectlist(entry)
            if entry_ol is not None:
                for p in entry_ol:
                    if not ln(p.tag).endswith("FunctionListEntryParameter"):
                        continue
                    pa = own_attrs(p)
                    pname = pa.get("Name")
                    if pname is None:
                        continue
                    if "Value" in pa:               # inline literal value
                        params[pname] = pa["Value"]
                    else:                            # linked tag/screen name
                        linked = first_linklist_name(p, ("Value", "Tag"))
                        if linked is not None:
                            params[pname] = strip_tag_quotes(linked)
            if params:
                fn["params"] = params
            calls.append(fn)
        events.append({"on": on, "calls": calls})
    return events


def parse_properties(el):
    """{propertyName: tagName} from <Hmi.Screen.Property> nodes (e.g. ProcessValue, MaximumValue)."""
    tags = {}
    for prop in el.iter():
        if ln(prop.tag) != "Hmi.Screen.Property":
            continue
        name = own_attrs(prop).get("Name")
        if not name:
            continue
        tag = dynamic_tag(prop)
        if tag:
            tags[name] = tag
    return tags


def parse_faceplate(el):
    """{type, interface:{propName: tag|literal}} for a FaceplateInstance."""
    a = own_attrs(el)
    iface = {}
    for ip in el.iter():
        if ln(ip.tag) not in ("Hmi.Screen.InterfacePropertySimple",
                              "Hmi.Screen.InterfacePropertyText"):
            continue
        name = own_attrs(ip).get("Name")
        if not name:
            continue
        tag = dynamic_tag(ip)
        if tag:
            iface[name] = strip_tag_quotes(tag)
        else:
            # literal text interface value (e.g. button caption inside the faceplate)
            ml = None
            for sub in ip.iter():
                if ln(sub.tag) == "MultilingualText":
                    ml = sub
                    break
            if ml is not None:
                texts = short_culture(multilingual(ml))
                if texts:
                    iface[name] = texts.get("de") or next(iter(texts.values()))
    fp = {"type": a.get("FaceplateTypeName"), "interface": iface}
    return fp


def parse_font(el):
    """{size, style} from the de-DE FontItem, if present and non-default."""
    ol = own_objectlist(el)
    if ol is None:
        return None
    for f in ol:
        if ln(f.tag) != "Hmi.Globalization.MultiLingualFont":
            continue
        for item in f.iter():
            if not ln(item.tag).endswith("FontItem"):
                continue
            a = own_attrs(item)
            if a.get("Culture") == "de-DE":
                font = {}
                if a.get("FontSize"):
                    font["size"] = to_num(a["FontSize"])
                if a.get("FontStyle"):
                    font["style"] = a["FontStyle"]
                return font or None
    return None


def parse_text(el):
    """{de,en,es,...} from the item's Text / TextOn / TextOff MultilingualText blocks."""
    out = {}
    for ml in el.iter():
        if ln(ml.tag) != "MultilingualText":
            continue
        if comp(ml) not in TEXT_ROLES:
            continue
        role = comp(ml)
        texts = short_culture(multilingual(ml))
        if not texts:
            continue
        if role == "Text":
            out.update(texts)
        else:                       # TextOn / TextOff -> prefix to avoid clobbering
            for k, v in texts.items():
                out.setdefault(role.lower() + "_" + k, v)
    return out


def parse_item(el, kind, layer):
    a = own_attrs(el)
    item = {
        "layer": layer,
        "kind": kind,
        "name": a.get("ObjectName"),
        "x": to_int(a.get("Left", "0")) or 0,
        "y": to_int(a.get("Top", "0")) or 0,
        "w": to_int(a.get("Width")),
        "h": to_int(a.get("Height")),
    }

    if "Mode" in a:
        item["mode"] = a["Mode"]
    elif kind == "IOField":
        item["mode"] = "InputOutput"

    # numeric format (IOField / Bar)
    fmt = {}
    if a.get("FieldLength"):
        fmt["fieldLength"] = to_int(a["FieldLength"])
    if a.get("FormatPattern"):
        fmt["pattern"] = a["FormatPattern"]
    if a.get("Precision"):
        fmt["precision"] = to_int(a["Precision"])
    if fmt:
        item["format"] = fmt

    # Bar static scaling
    if a.get("MinimumValue") is not None and a.get("MinimumValue") != "":
        item["min"] = to_num(a.get("MinimumValue"))
    if a.get("MaximumValue") is not None and a.get("MaximumValue") != "":
        item["max"] = to_num(a.get("MaximumValue"))

    text = parse_text(el)
    if text:
        item["text"] = text

    tags = parse_properties(el)
    # GraphicIOField / some items put the picture list in a direct LinkList
    pic = None
    for c in el:
        if ln(c.tag) == "LinkList":
            for link in c:
                if ln(link.tag) == "PictureList":
                    nm = link.find("Name")
                    if nm is not None:
                        pic = nm.text
    if pic:
        item["pictureList"] = pic
    if tags:
        item["tags"] = tags

    if kind == "FaceplateInstance":
        item["faceplate"] = parse_faceplate(el)

    events = parse_events(el)
    if events:
        item["events"] = events

    font = parse_font(el)
    if font:
        item["font"] = font

    return item


def walk(el, layer, items, layer_stats, skip_kinds):
    """Depth-first walk; track nearest ScreenLayer ancestor for membership."""
    for child in el:
        kind = screen_kind(child.tag)
        if kind == "ScreenLayer":
            a = own_attrs(child)
            name = a.get("Name") or f"Layer_{a.get('Index', '?')}"
            stat = {
                "name": name,
                "index": to_int(a.get("Index")) if a.get("Index") is not None else None,
                "visible": a.get("Visible", "true").lower() != "false",
                "visibleES": a.get("VisibleES", "true").lower() != "false",
                "itemCount": 0,
            }
            layer_stats.append(stat)
            walk(child, name, items, layer_stats, skip_kinds)
        elif kind in ITEM_KINDS and comp(child) == "ScreenItems":
            if kind in skip_kinds:
                continue
            items.append((layer, parse_item(child, kind, layer)))
            # do not recurse into the item (its sub-objects belong to it)
        else:
            walk(child, layer, items, layer_stats, skip_kinds)


def extract(path, visible_only=False, skip_decor=False):
    tree = ET.parse(path)
    root = tree.getroot()

    screen_el = None
    for el in root.iter():
        if screen_kind(el.tag) == "Screen":
            screen_el = el
            break
    if screen_el is None:
        raise SystemExit("No <Hmi.Screen.Screen> element found - is this a TIA screen export?")

    sa = own_attrs(screen_el)
    screen = {
        "name": sa.get("Name"),
        "number": to_int(sa.get("Number")),
        "width": to_int(sa.get("Width")),
        "height": to_int(sa.get("Height")),
        "activeLayer": to_int(sa.get("ActiveLayer")),
    }

    skip_kinds = set(DECOR_KINDS) if skip_decor else set()
    raw_items, layer_stats = [], []
    walk(screen_el, None, raw_items, layer_stats, skip_kinds)

    vis = {s["name"]: (s["visible"] and s["visibleES"]) for s in layer_stats}
    items = []
    for layer, it in raw_items:
        if visible_only and not vis.get(layer, True):
            continue
        items.append(it)
        for s in layer_stats:
            if s["name"] == layer:
                s["itemCount"] += 1
                break

    return {
        "source": os.path.basename(path),
        "screen": screen,
        "layers": layer_stats,
        "items": items,
    }


def main():
    ap = argparse.ArgumentParser(description="Extract a clean JSON inventory from a TIA Portal HMI screen export.")
    ap.add_argument("input", help="TIA screen export .xml")
    ap.add_argument("-o", "--output", help="output .json (default: <input>.json)")
    ap.add_argument("--visible-only", action="store_true",
                    help="drop items on layers that are not visible (Visible/VisibleES = false)")
    ap.add_argument("--skip-decor", action="store_true",
                    help="drop decorative shapes (Line, Circle, Polyline, Ellipse, Polygon, Rectangle)")
    args = ap.parse_args()

    data = extract(args.input, visible_only=args.visible_only, skip_decor=args.skip_decor)

    out_path = args.output or (os.path.splitext(args.input)[0] + ".json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    kinds = {}
    for it in data["items"]:
        kinds[it["kind"]] = kinds.get(it["kind"], 0) + 1
    print(f"Wrote {out_path}")
    print(f"  screen : {data['screen']['name']}  ({data['screen']['width']}x{data['screen']['height']})")
    print(f"  layers : {len(data['layers'])}  ({sum(1 for s in data['layers'] if s['itemCount'])} non-empty)")
    print(f"  items  : {len(data['items'])}")
    for k in sorted(kinds):
        print(f"           {k}: {kinds[k]}")


if __name__ == "__main__":
    main()
