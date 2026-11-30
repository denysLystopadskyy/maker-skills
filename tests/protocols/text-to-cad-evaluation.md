# Evaluation: earthtojake/text-to-cad (plugin `text-to-cad`)

Evaluated 2026-11-30, version 0.11.21 (MIT). Method: installed from the marketplace, then read files only.
No skill was invoked, no script or `cad` command was run, nothing touched the network or a printer.

All paths are relative to the plugin root (`~/.claude/plugins/cache/earthtojake/text-to-cad/0.11.21/`).
Citations are `path:line`. Their text is paraphrased, not copied.

Install note: the marketplace is registered as `earthtojake` and the plugin as `text-to-cad`, so the id is
`text-to-cad@earthtojake` (the brief's `cad@text-to-cad` does not exist; `.claude-plugin/marketplace.json:2,13`).
The manifest ships only skills, no hooks and no MCP config (`.claude-plugin/plugin.json`, the `skills` key).

Skills shipped: cad, engineering-drawing, fea, pcb, print3d, render, robot-simulation, sendcutsend
(`skills/*/SKILL.md`). All but cad and print3d are out of scope for maker.

## X2D / Bambu Studio support

- **No X2D support, no Bambu Studio CLI support.** A repo-wide search finds no mention of the X2D (or any other
  Bambu model, apart from an X1C name in a test fixture, `tests/python/packages/cad/test_orcaslicer.py:146,149`).
- **The slicer is OrcaSlicer, not Bambu Studio.** `skills/print3d/SKILL.md:3` and `:42-46` use the OrcaSlicer
  command line; the slice command is at `:76-82`.
- **Bambu is a hand-off only.** `skills/print3d/SKILL.md:92-103` sends a sliced `.gcode.3mf` to Bambu Connect, and an
  unsliced model to the Bambu Studio GUI. Bambu Studio is launched only to open a file
  (`skills/print3d/SKILL.md:113-115`: `open -a BambuStudio <file>` / `bambu-studio <file>`), never headless slicing.
- **Bambu Studio is known to the plugin only as a viewer target** (`packages/cad/src/cad_server/_internal/apps.py:68,77,110,125,141,158,177`:
  app names, bundle id and install paths for "open in").
- **Their own OrcaSlicer preset helper is deprecated.** `cad orcaslicer presets|complete` merges `inherits` chains
  (`packages/cad/src/cad/orcaslicer/__init__.py:1-19,81-129`), and the maintainer says it is on its way out because
  OrcaSlicer 2.5 ships binary `.opc` caches (`packages/cad/src/cad_server/engine/docs/document-types-and-integrations.md:315-319`).
- **Ideas worth keeping for `bambu-studio-x2d`:**
  - Verify what was sliced by grepping the settings Orca writes at the end of the G-code
    (`skills/print3d/SKILL.md:65-71,126-136`: printer_model, nozzle_diameter, filament_type, nozzle_temperature,
    bed temperature, print time).
  - Never invent a printer, process or filament preset: a wrong bed size or temperature can damage the printer
    (`skills/print3d/SKILL.md:73-74`). Prefer a project file the person saved over hand-built presets (`:53-56`).
  - Give `--outputdir` an absolute path (`skills/print3d/SKILL.md:84-85`).
  - Pre-print checklist for the person: printer, plate type, nozzle, filament and AMS mapping, clear plate, someone
    nearby for the first layer; and do not report a print as started because a hand-off was made
    (`skills/print3d/SKILL.md:117-119`).
  - Slicer presence check and per-OS launch commands (`skills/print3d/SKILL.md:42-46,113-115`).

## Network printer control

- **There is none.** The print3d skill does not talk to a printer. It builds a `bambu-connect://import-file?path=...&name=...&version=1.0.0`
  link (percent-encoded path and name) and opens it with the OS, so Bambu's own desktop app takes over; the person
  chooses the printer and presses Print there (`skills/print3d/SKILL.md:94-98,105-115`).
- **Credentials needed by the plugin: none.** The skill states it never asks for access codes
  (`skills/print3d/SKILL.md:97`). A search of `skills/` for access code or serial finds only that line and an
  unrelated robotics use of "serial" (`skills/robot-simulation/references/srdf-authoring.md:29`). The Bambu Connect
  route needs the person signed in to their Bambu account inside Bambu's app (`skills/print3d/SKILL.md:94-96`).
- **No MQTT, FTPS or LAN protocol code.** A search of the Python source for socket, ftplib, paho, http.client and
  urllib finds no printer client. The only outbound HTTP in the engine package is:
  - update checks against PyPI / GitHub (`packages/cad/src/cad_server/updates.py:177-180,253-256`);
  - fetching the plugin source tarball from `codeload.github.com` (`packages/cad/src/cad_server/plugin/source.py:165-167,198`);
  - an analytics module (`packages/cad/src/cad_server/analytics.py:1094-1100`). Per its own header (`:1-30`) it records
    a random install id, tool call counts, OS and agent-app name, and no file content. Per its source, opt-out env vars
    are `DO_NOT_TRACK=1` and `CAD_TELEMETRY=0` (`packages/cad/src/cad_server/analytics.py:121,818`).
  - The local viewer is served on 127.0.0.1 with a token in its URL (`skills/cad/SKILL.md:94`).
- **Consequence for maker:** nothing here helps with LAN control. If maker ever sends to the X2D directly (LAN mode:
  access code, serial, MQTT 8883 and FTPS 990 on Bambu printers), that is new work and a deliberate security
  decision. The safe default to adopt is this plugin's: hand off to Bambu Studio or Bambu Connect, never store or ask
  for the access code. (The port numbers are general Bambu knowledge, not from this plugin.)
- **Side effects of using the plugin:** it installs a Python tool with `uv tool install --force cad`
  and may run `cad update` (`skills/print3d/SKILL.md:26-28`, `skills/cad/SKILL.md:38-40`), and it starts a local server
  (`skills/cad/SKILL.md:47`).

## DFM checks worth porting

Source of the numbers: `skills/cad/references/manufacturing-printing.md` (cited as `mp.md`). The rules are general
guides from Hubs, Protolabs and Xometry, with some marked "own" by the author (`mp.md:9-12`; sources list at
`packages/cad/src/cad/_internal/dfm/printing.py:78-110`). They are FDM unless stated. All are defaults to adjust per
printer and nozzle, not Bambu limits.

| Rule | Value | Cite |
| --- | --- | --- |
| Orientation | model it Z up, on its largest flat face, and check as it stands | `mp.md:14-15` |
| Self-supporting overhang | slope of 45 degrees or more from horizontal prints without support; chamfer 45 degrees rather than a flat underside | `mp.md:16-18`, `printing.py:49` |
| Bridge (flat ceiling) | at most 5 mm unsupported (author's own figure) | `mp.md:18-19` |
| Horizontal round hole | up to 10 mm diameter unsupported; wider: teardrop it, or turn the part so the hole is vertical (own figure) | `mp.md:19-20`, `printing.py:57` |
| Standing wall, minimum | 0.8 mm = two beads of a 0.4 mm nozzle; scale as 2 x nozzle for other nozzles (own scaling) | `mp.md:21-22`, `printing.py:129-130` |
| Skin lying in the layer plane (floor, living hinge) | at least 2 layers; under 1 layer it is not printed at all | `mp.md:23-25`, `printing.py:134-135` |
| Holes | 1 mm or wider, vertical where possible | `mp.md:26-27` |
| Pins | 1 mm, never thinner than the free-wall minimum | `mp.md:27-28` |
| Embossed text | 1 mm high (engraving depth figures are SLA/SLS) | `mp.md:28-29` |
| Knife edge | a convex edge with under 45 degrees of material thins out: blunt it to the wall minimum or open it to 45 degrees or more (own, warning) | `mp.md:31-34` |
| Hollow part | FDM prints a sealed cavity as infill; powder processes need a 3.5 mm escape hole per cavity (not FDM) | `mp.md:35-38,110-111` |
| Fit between parts printed together (print in place) | clearance under 0.76 mm fuses; for a fit made after printing, about 0.3 mm is common practice and no rule | `mp.md:39-42` |
| Warping | on FDM, warn for a long flat contact in materials that warp: ABS, nylon, nylon-GF, PC, PC/ABS, PP, PEEK, PEI, POM, PBT | `printing.py:65`, `mp.md:58-59` |
| Build volume | check the part fits the person's printer, lying its best way, also across the bed corners; assume a typical 200 x 200 x 200 mm machine only when none given, and say it was assumed | `mp.md:60-63`, `printing.py:115-118` |
| Stair stepping | judged from layer height, default 0.2 mm for FDM | `mp.md:70`, `printing.py:52` |
| Printer data | read the bed and nozzle from a 3MF saved by OrcaSlicer or Bambu Studio, rather than copying printer numbers; a preset with only its differences from a parent has no volume | `mp.md:64-69` |
| Orientation ranking | rank the six axis orientations and largest flat faces by support, height and finish; the ranking judges nothing | `mp.md:77-78` |

Process points worth copying (not numbers):

- **Result contract.** Last line and exit status are the verdict: OK (0, warnings may remain), FAILED (1), NOT CHECKED (3,
  something was not judged and is never a pass), 2 for a refused command (`skills/cad/SKILL.md:208-211`).
  A check that cannot decide has shown nothing (`skills/cad/SKILL.md:172-174`).
- **Report what the check cannot see**: tree supports, support density, lattices, text legibility, tolerance
  stack-ups, residual stress (`mp.md:121-129`; `skills/cad/SKILL.md:175-176`).
- **Hand-off wording**: process, material judged with, findings left, and that the rules are general practice rather
  than a shop's own limits (`skills/cad/SKILL.md:212-213`).
- **Never add features nobody asked for**: no draft, reliefs or supports unless a process is named or implied
  (`skills/cad/SKILL.md:186-188`); do not drop or shrink a requested feature to get a build through
  (`skills/cad/SKILL.md:177-178`); a missing dimension that changes the result is the person's to settle, and a value
  chosen in its place is a reported assumption (`skills/cad/SKILL.md:179-180`).
- **Numbers come from geometry, not pictures** (`skills/cad/SKILL.md:167`); build the process limits in before modelling,
  not as a review at the end (`skills/cad/SKILL.md:201-203`).
- **Caveat on sampling for mesh checks**: wall thickness on a mesh is sampled and can miss small places
  (`mp.md:92-96`). Relevant only if fdm-part-design ever checks STL instead of the Fusion model.

Not portable as is: the checks are implemented in their `cad` Python engine (`packages/cad/src/cad/_internal/dfm/printing.py`,
977 lines), which uses build123d, not Fusion. Port the rules and the process, not the code.

## Trigger overlap with maker

Descriptions compared: `skills/cad/SKILL.md:3`, `skills/print3d/SKILL.md:3`.

- **cad vs fusion-design.** Both claim "model / design / edit a part, export STEP/STL/3MF". cad's description is broad
  (any request to model, change, measure, inspect, animate, export or convert a part or CAD file) and also covers
  "check whether a part can be printed", which overlaps fdm-part-design. With both installed the model could pick
  cad for a Fusion request, since cad does not mention Fusion at all.
- **print3d vs bambu-studio-x2d.** print3d claims "sliced, printed or sent to their printer (Prusa, Bambu Lab, Creality,
  Voron and most FDM printers)" and names Bambu Lab. Overlap: a request to slice for the X2D matches both, and
  print3d would route to OrcaSlicer and Bambu Connect, which is a different slicer from the one maker targets.
- **print3d defers printability to cad** (`skills/print3d/SKILL.md:11-13`), so the printability trigger overlaps
  fdm-part-design through cad.
- **No hooks, no MCP servers** are registered by the plugin, so the overlap is limited to skill descriptions.
- **Mitigation if both ever coexist:** maker descriptions should name Fusion, Bambu Studio CLI and X2D explicitly.
  Not needed while it is not installed.

## Verdict

**Not used as a dependency (the maintainer's decision).** The plugin has no X2D or Bambu Studio CLI support and no network
printer control, its engine uses a different CAD kernel, it runs a local server and update checks, and its skill
descriptions overlap with two maker skills.

Port into maker:

1. **fdm-part-design**: the rule table above (45-degree overhang, 5 mm bridge, 10 mm horizontal hole, 0.8 mm wall as
   2 x nozzle, 2-layer skin, 1 mm pins/holes/text, knife-edge, 0.76 mm print-in-place fuse, warp list,
   build-volume fit) with each number marked as general practice, plus the OK / FAILED / NOT CHECKED contract,
   the "what the check cannot see" statement and the no-unrequested-features rule.
2. **bambu-studio-x2d**: preset-safety rule (never invent presets; prefer a saved project), absolute `--outputdir`,
   verifying the slice's embedded settings against the printer, the pre-print checklist, and "a hand-off is not a
   started print". Replace OrcaSlicer with Bambu Studio CLI and X2D specifics, which this plugin does not provide.
3. **fusion-design**: the "show the model, check numbers by geometry, not by picture" discipline
   (`skills/cad/SKILL.md:155-180`) and recording the process on the part so later checks are the same.
4. **Security stance**: no access code handling by default (`skills/print3d/SKILL.md:97`). Direct LAN control is out of
   scope for v0.1 unless decided separately.

Open questions the plugin does not answer: Bambu Studio CLI flags for the X2D, X2D build volume and nozzle options,
AMS mapping from the command line.
