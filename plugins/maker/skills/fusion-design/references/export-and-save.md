# Export folders, saving and hub consent

## Export layout

Export into a folder next to the project (never the repo, never the user's cloud folder):

| Folder | Contents | Purpose |
|---|---|---|
| `print/` | one `.3mf` per printable component | final print jobs |
| `test/` | `.3mf` of fit coupons and cheap test pieces | print these first (see `fdm-part-design`) |
| `do-not-print/` | `<doc>.f3d` archive, `<doc>.step` whole design | editing and exchange, never sliced |

Base folder: env var `MAKER_EXPORT_DIR` if set, else `~/Documents/<document name>/export`. The variable is read inside the Fusion process, so a `export` in your shell never reaches it: to redirect exports, set `os.environ["MAKER_EXPORT_DIR"]` at the top of the copied script (it then stays set in that Fusion session until Fusion restarts or the script pops it) or edit `export_dir()`. `template_part.py` implements this in `export_dir()` and `export_all(folders)`; it raises if a written file is missing or empty. 3MF per component keeps each material a separate object, which the slicer needs for multi-material.

Tell the user the absolute path of the folder and the file list. Slicing, support checks and printer settings belong to `bambu-studio-x2d`; design-for-print rules (orientation, bridges, fits, material) belong to `fdm-part-design`. Never send anything to a printer.

## Saving

- Building a document with a script does NOT update a saved document. A new run makes a new document, so earlier saved versions stay as they were. If the user wants the new geometry in an existing design, say so and let them save a new version deliberately.
- Saving to the Fusion cloud hub (`document` save operation or `doc.save()`) needs the user's explicit consent in this session, every time: it writes to their account and creates a version. Ask first, state the document name, then save. Without a yes, keep the work unsaved in Fusion and export files locally.
- Closing without saving is destructive for that document only. Close a document only if you created it in this session, after verifying its name, and tell the user. Never close or save any other open document.
- Local exports (`.f3d`, `.step`, `.3mf` to a folder) need no hub consent.

## After the build

1. `check.py` with `--read-only`: `CHECK unhealthy=0 interference=0`, or explain the exceptions.
2. Compare bbox and volume with the requested sizes.
3. Export, list the files.
4. Reply with the template from `SKILL.md`, including `Manual recipe`.
