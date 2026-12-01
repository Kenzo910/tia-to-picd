#!/usr/bin/env python3
"""gen_tags_config.py - generate an SC.Tags2 OPCUA *Tags* config from a PictureDesigner page.

Scans a .xaml for every PicDTagBinding path (plus FromHMI= write-tags and command tags) and
writes `SC.Tags2.Tags.<Page>.Config.xml`: the device(s) the tags live on, and one <Tag> per
distinct tag mapping a Tag Id to an OPC UA nodeid.

This is what CONNECTS the page's controls to PLC variables:
  PicDTagBinding "<Device>.<TagId>"  ->  SC.Tags2 finds device <Device> + tag <TagId>
                                     ->  reads/writes the nodeid on the PLC.

Therefore the page's bindings must be device-prefixed (e.g. X1_PLC.<TagId>); the Tag Id is the
binding path with that leading "<device>." removed.

Usage:
  python gen_tags_config.py <page.xaml> --device X1_PLC [--ns 3] [-o out.xml]

nodeid: best-effort TIA OPC UA string id `ns=<n>;s="seg"."seg"[idx]."seg"`. VERIFY against the
        PLC (namespace index, exact addressing) or resolve precisely via Openness resolve_binding.
PlcType: inferred from the control (Boolean for CheckBox/LED/Button, String for TextBox); omitted
        for numeric fields (optional in the format). `Type=` (UDT) is only for structured tags.
"""
import argparse
import os
import re

CTRL_BOOL = {"CheckBoxUserLock", "RadioButtonUserLock", "VerticalLED", "VerticalLEDBool",
             "ButtonUserLock", "ButtonInvisible", "ButtonLedUserLock"}
CTRL_STR = {"TextBoxUserLock"}


def to_nodeid(tagid, ns):
    """Best-effort TIA OPC UA string nodeid: quote each dotted segment, keep [idx] on its segment."""
    segs = []
    for p in tagid.split("."):
        m = re.match(r"^([^\[]+)(\[\d+\])?$", p)
        if m and m.group(2):
            segs.append(f'"{m.group(1)}"{m.group(2)}')
        else:
            segs.append(f'"{p}"')
    return f"ns={ns};s=" + ".".join(segs)


def main():
    ap = argparse.ArgumentParser(description="Generate an SC.Tags2 OPCUA Tags config from a PicD page.")
    ap.add_argument("xaml")
    ap.add_argument("--device", default="X1_PLC", help="OPCUADevice Id the tags belong to")
    ap.add_argument("--ns", type=int, default=3, help="OPC UA namespace index for the nodeids")
    ap.add_argument("-o", "--output")
    args = ap.parse_args()

    text = open(args.xaml, encoding="utf-8-sig").read()
    page = os.path.splitext(os.path.basename(args.xaml))[0]
    prefix = args.device + "."

    tags, order = {}, []   # tagid -> PlcType|None

    def add(path, ctrl):
        path = path.strip()
        if not path or "TODO_" in path:
            return
        tid = path[len(prefix):] if path.startswith(prefix) else path
        if tid in tags:
            return
        tags[tid] = "Boolean" if ctrl in CTRL_BOOL else ("String" if ctrl in CTRL_STR else None)
        order.append(tid)

    for m in re.finditer(r"<([A-Za-z0-9_]+):\1\b([^>]*?)/?>", text):
        ctrl, attrs = m.group(1), m.group(2)
        for b in re.finditer(r"\{PicDTagBinding\s+([^,}]+?)(?:,([^}]*))?\}", attrs):
            add(b.group(1), ctrl)
            fm = re.search(r"FromHMI=([^,}]+)", b.group(2) or "")
            if fm:
                add(fm.group(1), ctrl)
        cp = re.search(r'CommandParameter="([^"@]+)@', attrs)
        if cp:
            add(cp.group(1), ctrl)

    out = ["<!-- SC.Tags2 OPCUA tags for PictureDesigner page: %s -->" % page,
           "<!-- Auto-generated from the page's PicDTagBinding paths. -->",
           "<!-- nodeids are BEST-EFFORT (ns=%d). Verify against the PLC, or resolve via Openness. -->" % args.ns,
           "<OPCUATags>", "<OPCUADevices>",
           '<OPCUADevice Id="%s"/>' % args.device,
           "</OPCUADevices>", "<Tags>"]
    for tid in order:
        pt = tags[tid]
        attr = ' PlcType="%s"' % pt if pt else ""
        out.append('<Tag Id="%s"%s><![CDATA[%s]]></Tag>' % (tid, attr, to_nodeid(tid, args.ns)))
    out += ["</Tags>", "</OPCUATags>"]

    out_path = args.output or os.path.join(os.path.dirname(args.xaml),
                                           "SC.Tags2.Tags.%s.Config.xml" % page)
    with open(out_path, "w", encoding="utf-8") as f:   # no BOM / no xml-decl, matching the example
        f.write("\n".join(out) + "\n")
    print("wrote %s  ( %d tags, device %s )" % (out_path, len(order), args.device))


if __name__ == "__main__":
    main()
