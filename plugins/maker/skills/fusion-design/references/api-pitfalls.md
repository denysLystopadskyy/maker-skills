# Fusion API pitfalls (hard-won)

Items marked (verified) were seen failing in real builds or in the live check of this skill. Items marked (unverified) are standard API behaviour or advice from memory: check them before relying on them. They apply to any script run through `fmcp.py run-script`. The working helpers (`prism_y`, `cut_into`, `engrave`, `combine`) live in `scripts/template_part.py`.

## Script runner

| Pitfall | Rule |
|---|---|
| The runner calls `run(context)` from the script. (verified) A script without `def run(...)` re-runs the previous script's `run`, so a stray one-liner can rebuild a whole model | Every script defines `def run(_context):`. `fmcp.py` refuses a file without it |
| (verified) `try/except` inside `run()` swallows the traceback; the user sees "success" and a half-built model | Do not catch exceptions inside `run()`. Let the error surface. Catch only around one attempt in a retry loop (`prism_y`, `cut_into`) and re-raise when attempts run out |
| A script that only reads still counts as a write unless declared | Read-only scripts (`check.py`, listing documents) use `--read-only`. It also lets them run while a command dialog is open. The server enforces the claim |
| `print()` output is the only return channel | Print the numbers you will verify (bbox, volume, counts) and read them back |
| Each build script creates a NEW document | Never close the user's documents. Close only the document you created, by name, and only after checking the name |

## Units and coordinates

- (verified) The API is in **cm**. Convert every mm value (`mm(v) = v / 10`) and convert bbox values back (`* 10`). A hole of 5 passed raw is a 50 mm hole.
- Use `sketch.modelToSketchSpace(Point3D)` for world points. Sketch axes on XZ, offset and face planes are flipped or rotated relative to the world; do not assume x,y of the sketch are world x,y.
- On `xZConstructionPlane` the reported plane normal is +Y, yet offsets and extrude distances on a sketch there did not follow it in earlier builds (sign flips by case). Treat the sign as unknown and trial it, see below.

## Direction of extrude and cut

- Direction is not guessable on XZ planes, offset planes and faces. Derive it from geometry, then verify the result.
- (verified) Prisms: `prism_y` tries the four sign combinations of start offset and distance and keeps the one whose bounding box equals the requested range; wrong attempts are deleted.
- (verified: live check on a top face, volume dropped) Cuts and engraving: a face at the **top** of the body's bounding box cuts **downward** (negative distance on an upward plane), a face at the **bottom** cuts **upward**. Engraving on a top face must cut downward, otherwise the text is a floating ghost body or nothing at all.
- Verify a cut by volume: `body.physicalProperties.volume` must decrease. If it does not, delete the feature and try the other direction; if both fail, raise.
- Verify a join by bounding box or volume increase.

## Stale references

- After `feature.deleteMe()` or after a combine, `BRepBody` objects you held can be invalid. Re-fetch by name (`comp.bRepBodies.itemByName(...)`) before the next operation.
- Name bodies and components when you create them, so later steps can find them. A combine with `isKeepToolBodies = False` consumes the tool bodies.

## Text

- `sketchTexts.createInput2(text, height_cm)` plus `setAsMultiLine(p0, p1, alignments...)`. (unverified) The box width `height * 0.75 * len(text) + 2` is a rule of thumb from earlier builds; check the text is not wrapped.
- (verified in earlier builds, not in the live check) A face that is read from behind (a bottom face, or a back face seen from the other side) needs `isHorizontalFlip = True`, or the engraving is mirrored.
- (verified) `template_part.engrave` cuts from the sketch text object (`createInput(sketch_text, CutFeatureOperation)`) and the volume dropped in the live check. Whether a profile also works was not tried.

## Angled features (pegs, tilted bosses)

(verified in earlier builds, not re-run in the live check)

Build an angled construction plane (`setByAngle(line, angle, plane)`) from a helper line on the face plane, sketch the circle on it, extrude two-sided. The tilt sign is not guessable: try both, keep the body whose centre of mass lies on the wanted side, delete the rest. Fillet the root last.

## Fillets and chamfers

Apply them last, on edges selected by geometry (for example "lines parallel to Z" for corner rounding), and treat a failed fillet as a real failure when the part needs it: report it, do not silently skip. Overlarge radii fail (unverified rule of thumb: stay below about half the thinnest adjacent wall).

## Multi-material

One material = one component (or at least one body). (unverified for multi-body 3MF) Two materials in one body cannot be separated in the slicer; separate components give the slicer separate objects. Open the 3MF in the slicer and confirm the objects before printing. Name each component after the exported file.

## Connection problems

- (verified) The Claude Desktop "Autodesk Fusion" extension can fail in Claude Code sessions with `Version negotiation failed`. Then use the HTTP server directly: `claude mcp add --transport http --scope user autodesk-fusion http://127.0.0.1:27182/mcp` (active from the next session), or call `fmcp.py` now.
- Fusion must be running, with Preferences > General > API > Fusion MCP Server switched on. Without it the port refuses connections (`fmcp.py` exit 3).
