---
name: fusion-design
description: Use when designing, modelling, verifying or exporting a part in Autodesk Fusion (Fusion 360) - building it through the Fusion MCP server or Fusion API scripts (extrude, holes, fillets, engraved text, pegs, dovetails, several bodies or materials), exporting 3MF/STEP/f3d, or when Fusion tools are missing in the session, "Version negotiation failed", ECONNREFUSED or the MCP port 27182 does not answer. Builds new documents; does not modify the user's existing designs. Also when the user wants to learn Fusion and repeat the steps by hand. Not for print design rules (orientation, bridges, fits) or slicing.
---

# Fusion design through MCP, with a manual recipe

You build parts in Autodesk Fusion by running Python through Fusion's local MCP server, check them, export them, and teach the user how to repeat them by hand. Design-for-print rules (orientation, bridges, fits, material) live in `fdm-part-design`; slicing and the headless support check live in `bambu-studio-x2d`. Use them, do not restate them.

## Language

Reply in the language the user writes in. Fusion UI names, commands and menu paths stay in English exactly as the app shows them (`Create -> Extrude`, `Modify -> Fillet`). Script comments and the heading `Manual recipe` stay English.

## 1. Reach Fusion

Plugin root is the folder that holds `skills/`. Helper: `FMCP="${CLAUDE_PLUGIN_ROOT}/skills/fusion-design/scripts/fmcp.py"`.

1. If `fusion_mcp_*` tools are already in the session, use them (script = `fusion_mcp_execute` with `featureType: "script"`).
2. Otherwise do not give up and do not ask the user to model by hand. Check, in this order:
   - `python3 "$FMCP" list` prints the tool names when Fusion MCP answers. If it works, use `fmcp.py` for the whole session.
   - `claude mcp get autodesk-fusion` shows whether a server is configured and failing. The Claude Desktop "Autodesk Fusion" extension can fail in Code sessions with `Version negotiation failed`.
   - Offer the permanent fix as a command for the user to run (it changes their config, so do not run it unasked): `claude mcp add --transport http --scope user autodesk-fusion http://127.0.0.1:27182/mcp` (active from the next session). `fmcp.py` works meanwhile.
3. Exit 3 = Fusion MCP not reachable. Tell the user exactly what the message says: start Fusion and switch on Preferences > General > API > Fusion MCP Server. Then deliver the script and the manual recipe, marked `NOT BUILT`. Never claim a build that did not run.

`fmcp.py` commands (stdlib, `--port` default 27182): `list`; `call TOOL ARGS.json`; `run-script FILE.py [--read-only]`. Exit 0 ok, 1 script or tool error or no answer in 300 s (check Fusion before re-running), 2 bad usage (a script without `def run(_context):` is refused), 3 unreachable.

## 2. Build with a script

Before modelling a part that will be printed, apply `fdm-part-design` (orientation, bridges, fits). Start from `scripts/template_part.py` (copy it to the working folder, edit `PARAMS` and `build()`). It already holds `box`, `prism_y`, `hole`, `engrave`, `cut_into`, `combine`, `new_comp` and `export_all`. Full reasons in `references/api-pitfalls.md`; the non-negotiable rules:

| Rule | Why |
|---|---|
| Millimetres in your head, cm in the API: convert with `mm()` / `vi()` | A raw 5 is a 50 mm hole |
| World points go through `sketch.modelToSketchSpace` | Sketch axes are flipped on XZ, offset and face planes |
| Never guess extrude or cut direction. Derive it from the face position against the body bounding box (top face cuts down, bottom face cuts up) and verify | Engraving on a top face must cut downward, or nothing is cut |
| Verify every cut by volume (`physicalProperties.volume` must drop) and every prism by bounding box. On failure delete the feature and try the other sign, then raise | Wrong direction fails silently |
| Re-fetch bodies by name after `feature.deleteMe()` or a combine | Held references go stale |
| Define `def run(_context):` and put no `try/except` inside it | A script without `run` re-runs the previous script; swallowed errors look like success |
| Text on a face read from behind: `isHorizontalFlip = True` | Otherwise mirrored |
| Create a NEW document per build. Never close, save or edit a document you did not create | The user may have other work open |

Run: `python3 "$FMCP" run-script my_part.py`. Read the printed bbox and volume back and compare with the requested sizes.

## 3. Verify (mandatory)

After every build, before saying "done":

```bash
python3 "$FMCP" run-script "${CLAUDE_PLUGIN_ROOT}/skills/fusion-design/scripts/check.py" --read-only
```

Last line `CHECK unhealthy=0 interference=0` is clean. Read the rest: bounding box, volume and minZ per body, cylinder faces (hole or peg diameter and axis). Compare diameters and sizes with the request. Interference between bodies that must touch or overlap is expected, say so; otherwise it is a defect. Reading is `--read-only`; never pass that flag to a script that builds.

## 4. Export and save

Folders `print/`, `test/`, `do-not-print/` (plus `.f3d` and `.step` there), one 3MF per component; `template_part.py` does it into `MAKER_EXPORT_DIR` or `~/Documents/<document name>/export`. Report the absolute folder and file list. Details: `references/export-and-save.md`.

- Saving to the Fusion cloud hub only with explicit user consent in this session. Local exports need none.
- A script that builds a new document does not update a saved one. Say so; the user saves a new version deliberately.
- Multi-material: each material is its own component with its own body, so the 3MF keeps them apart. Name each component after its file. Multi-material designs get verdict `NOT CHECKED` from the print check; the user verifies in Bambu Studio.
- Never send anything to a printer.

## 5. Response template

Every modelling answer uses this shape. `Manual recipe` is REQUIRED, last, also when nothing was built (script only, Fusion unreachable, user asked for advice only).

```
Result: built <document>, <components>, bbox <x y z> mm, volume <cm3>   |   NOT BUILT: <reason and next step>
Checked: <CHECK line>; <sizes versus request>; <volume drop for each cut>
Files: <absolute folder>, <file list>   |   not exported
Fusion: <document name>, unsaved (hub save only if you agree)
Manual recipe
1. <Command path in English> - <size> - <why>
...
(5 to 10 numbered steps)
```

Recipe rules (`references/manual-recipe-format.md`): English command names with menu path (Create -> Extrude, Modify -> Fillet, Modify -> Combine), real sizes from this part, one short why per step, fillets last, one hand check (Inspect -> Measure or Inspect -> Interference). The explanation is in the user's language. No code in the recipe.

## Red flags

| Thought | Counter |
|---|---|
| "No Fusion tools here, the user must draw it" | Run `fmcp.py list`, `claude mcp get autodesk-fusion`; fall back to script plus recipe |
| "Positive distance, it will go into the part" | Derive the direction and verify the volume dropped |
| "The script returned success, so the model is fine" | Run `check.py` and compare the numbers |
| "I will wrap `run()` in try/except to be safe" | Let the error surface |
| "Let me close the old document first" | Only a document you created, never the user's |
| "Save it to the hub, it is safer" | Only with explicit consent |
| "The recipe is optional, the script says it all" | The recipe is the point; it is the last section |
