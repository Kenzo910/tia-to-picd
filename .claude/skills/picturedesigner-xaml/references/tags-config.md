# SC.Tags2 tags config — connecting a page's controls to PLC variables

A PictureDesigner binding only works if the tag it names is **defined in SC.Tags2**. SC.Tags2 has
three config files (under `…\SC.Project\Config\SC.Tags2\`):

| File | Scope | Generate per page? |
|---|---|---|
| `OPCUA\SC.Tags2.Devices.*.Config.xml` | the PLC **connections** (`X1_PLC` → `opc.tcp://ip:port`, simulation, namespace) | **No** — project-level, set up once |
| `HMIElementConfig\HmiElementConfig.xml` | control→UDT-member map (see `hmi-element-mapping.md`) | **No** — project-level |
| `OPCUA\SC.Tags2.Tags.*.Config.xml` | the **tag map**: Tag Id → OPC UA nodeid, per device | **YES — emit one per page** |

## The resolution model (why the device prefix matters)

```
PicDTagBinding "X1_PLC.hmi.DD.Die.DieFct[1].active"
        │ device id          │ Tag Id (rest)
        ▼                     ▼
  SC.Tags2 device X1_PLC + tag "hmi.DD.Die.DieFct[1].active"
        ▼
  <Tag Id="hmi.DD.Die.DieFct[1].active"> nodeid </Tag>  →  ns=3;s="hmi"."DD"."Die"."DieFct"[1]."active"
```

So **bindings must be device-prefixed** (`<Device>.<TagId>`), and the tags config defines every
`<TagId>` under that `<Device>`. Without the entry the binding is `NameUnresolved` at runtime —
this is the fix for *"device id 'hmi' is not included in sc.tags2 configuration"*.

## Format (mirror `SC.Tags2.Tags.*.Config.xml`)

No `<?xml?>` declaration, no BOM — start with a comment, like the example.

```xml
<!-- SC.Tags2 OPCUA tags for PictureDesigner page: <Page> -->
<OPCUATags>
<OPCUADevices>
 <!-- device(s) the tags below live on; tag full-name = Id.<TagId>, or Component.<TagId> if Component set -->
 <OPCUADevice Id="X1_PLC"/>
</OPCUADevices>
<Tags>
 <Tag Id="hmi.DD.Die.DieFct[1].active" PlcType="Boolean"><![CDATA[ns=3;s="hmi"."DD"."Die"."DieFct"[1]."active"]]></Tag>
 <Tag Id="hmi.DD.Die.DieFct[1].startPos"><![CDATA[ns=3;s="hmi"."DD"."Die"."DieFct"[1]."startPos"]]></Tag>
 <Tag Id="MFA.FromHMI" Type="MFA_FromHMI"><![CDATA[ns=3;s="MFA"."Main"."HMI"."FromHMI"]]></Tag>
</Tags>
</OPCUATags>
```

Rules:
- **`Tag Id`** — allowed chars `a-z A-Z 0-9 _ [ ] .`, **no spaces**. We use the TIA tag path verbatim
  (dots/brackets kept) as the Id, so the binding is just `<Device>.` + that path.
- **nodeid** — in `<![CDATA[ … ]]>`. TIA OPC UA string id: `ns=<n>;s=` then each path segment quoted,
  with `[idx]` kept on its segment: `ns=3;s="hmi"."DD"."Die"."DieFct"[1]."active"`. The `ns` index and
  exact addressing are PLC-specific — **verify against the PLC**, or get the exact nodeid from Openness
  `resolve_binding` / `get_plc_tags`. The generator's nodeids are best-effort.
- **`PlcType`** (optional) — `Boolean, SByte, Byte, Int16, UInt16, Int32, UInt32, Int64, UInt64, Float,
  Double, String`. Infer from the control: CheckBox/LED/Button→`Boolean`, TextBox→`String`, numeric
  fields→omit (or `Float`/`Int32`).
- **`Type`** (optional) — only for **structured UDT** tags (e.g. `MFA_FromHMI`, `Gauge`); omit for base types.

## Generate it

```
python scripts/gen_tags_config.py <page.xaml> --device X1_PLC
```
→ `SC.Tags2.Tags.<Page>.Config.xml` next to the page (one `<Tag>` per distinct bound tag). Drop it
into `…\SC.Project\Config\SC.Tags2\OPCUA\` and make sure `X1_PLC` exists in the Devices config.

File name: `SC.Tags2.Tags.<Page>.Config.xml`.
