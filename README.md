# maker-skills

A Claude Code plugin marketplace with the `maker` plugin: skills for designing parts in Autodesk Fusion, designing FDM 3D-print parts, and checking models for a Bambu Lab X2D with Bambu Studio. Claude works from your description and drives the tools you already use, so you get geometry, print settings and slicing checks in one conversation.

## Install

```
claude plugin marketplace add denysLystopadskyy/maker-skills
claude plugin install maker@maker-skills
```

## Skills

- `fusion-design`: parametric modelling in Autodesk Fusion through its local MCP server, with a manual recipe
- `fdm-part-design`: wall thickness, tolerances, overhangs, bridges and orientation for FDM printing
- `bambu-studio-x2d`: Bambu Studio setting paths for the X2D and a headless slice check
- `photo-measure`: real sizes from one photo that shows the printed measuring plate (220 mm, CSI-style scale with coded corners)

## Commands

- `/maker:new-part`: design a new part from a brief, through model, check and export
- `/maker:print-check`: slice a model headless on the X2D profile and give a verdict (OK, FAILED or NOT CHECKED)

## Requirements

- macOS with Bambu Studio 02.09 (default path /Applications/BambuStudio.app; profiles read from ~/Library/Application Support/BambuStudio). Override with BAMBU and BAMBU_PROFILES.
- python3 and bash. Autodesk Fusion with Preferences > General > API > Fusion MCP Server switched on (local port 27182) for modelling.
- Printer: Bambu Lab X2D.
- `photo-measure` installs opencv-python-headless, numpy and pillow into its own environment in ~/.cache on first use (needs network once).

## Known limitations

- Dual-material setups cannot be checked headless (Bambu Studio CLI 02.09 crashes); the verdict is NOT CHECKED and you verify in the Bambu Studio preview.
- Only the 0.4 mm nozzle was exercised. The 0.6 nozzle currently fails in the CLI (return_code -102); 0.2 and 0.8 are untested.
- PETG is a geometry-only check (a temperature workaround is applied to the filament profile; the G-code is never printed).
- The check sees warnings and support placement. It does not see bridge sag, surface quality, fit tolerances or warping. Bridge spans over 30 mm are judged by a rule, because the slicer does not warn about them.
- fusion-design builds a new document each run; it does not edit your existing designs.
- Design numbers are general FDM practice, marked as estimates; print a test coupon.
- photo-measure was tested on synthetic photos only. It assumes straight edges you can see and no strong lens distortion (no 0.5x camera).
- Not affiliated with Autodesk or Bambu Lab; names are used to describe compatibility.

## Safety

- The skills instruct Claude never to send a job to a printer; the plugin contains no code that talks to a printer. Output stays on your machine until you send it yourself.
- The skills instruct Claude never to save to the Fusion cloud hub without your explicit consent; local exports need none.

## License

MIT. See [LICENSE](LICENSE).
