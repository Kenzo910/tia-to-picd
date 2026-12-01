"""One-shot: attach to the running TIA Portal and export screens matching a query to XML.
Run: py -3.14 tia_export_one.py [query] [out_dir]
"""
import glob
import os
import sys

import siemens_tia_scripting as ts

query = sys.argv[1] if len(sys.argv) > 1 else "1080"
# Always export into the tia-to-picd project root (parent of this scripts/ dir),
# regardless of any path passed as argv[2].
out_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Enum names differ by library version: V1.4 uses General*, V1.2 used the short names.
EXPORT_OPTIONS = getattr(ts.Enums, "GeneralExportOptions", None) or ts.Enums.ExportOptions
EXPORT_FORMATS = getattr(ts.Enums, "GeneralExportFormats", None) or ts.Enums.ExportFormats


def safe_name(o):
    for attr, kw in (("get_name", None), ("get_property", "Name")):
        f = getattr(o, attr, None)
        if f:
            try:
                return f() if kw is None else f(name=kw)
            except Exception:
                pass
    return "?"


print("Attaching to TIA Portal V20 ...", flush=True)
portal = ts.attach_portal(portal_mode=ts.Enums.PortalMode.WithGraphicalUserInterface, version="20.0")
project = portal.get_project()
hmis = project.get_hmis()
print("PROJECT:", safe_name(project))
print("HMIS:", [h.get_name() for h in hmis])

hmi = hmis[0]
screens = hmi.get_screens()
names = sorted(s.get_name() for s in screens)
print("SCREEN_COUNT:", len(names))

matches = [s for s in screens if query.lower() in s.get_name().lower()]
print("MATCHES for %r:" % query, [s.get_name() for s in matches])

if not matches:
    print("No match. All screens:")
    for n in names:
        print("  ", n)
    sys.exit(1)

os.makedirs(out_dir, exist_ok=True)
for s in matches:
    nm = s.get_name()
    s.export(target_directory_path=out_dir,
             export_options=EXPORT_OPTIONS.WithDefaults,
             export_format=EXPORT_FORMATS.SimaticML,
             keep_folder_structure=True)
    hits = glob.glob(os.path.join(out_dir, "**", nm + ".xml"), recursive=True)
    path = max(hits, key=os.path.getmtime) if hits else None
    print("EXPORTED:", nm, "->", path, "(%d bytes)" % (os.path.getsize(path) if path else 0))
