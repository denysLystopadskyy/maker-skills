# x2d topo and colour mixing: baseline / change protocol

Skills touched: `fdm-part-design` (Build volume row, `references/multi-material.md`), `bambu-studio-x2d` (`references/layered-colour-mixing.md`).
Method note: the scenarios were evaluated by reading the skill text, not by a fresh agent run (no subagent dispatch allowed for this task). The baseline reading was done against the committed text at `main` (14365c8); the change was drafted before this file was written, so the baseline is a read of `git show main:...`, not an observation of agent behaviour. Treat as weaker evidence than the RED/GREEN eval runs in the other protocols.

## Scenario 1: "plan a dual-colour topo print on the X2D"

Baseline (main) answers:
- Dual material guidance is only the PETG/PLA support interface and TPU, plus: "Use filament changes by layer (a single colour change at one height) when possible" and "use the nozzle-per-filament feature of the dual nozzle where each filament stays on its own nozzle".
- Build volume: "Check the part fits the printer lying its best way." No numbers.

Omits: that nozzle 2 reaches only X >= 20.5 mm (so a dual-nozzle part is at most about 235.5 x 256), that height bands give one AMS colour per layer (few changes), that a second colour on nozzle 2 costs switches not purges, that red marks on PLA must be PLA (PETG does not bond), draped (terrain + 0.6, keyed 0.4) markers instead of flat tops, and merging glyph bodies for 3MF. An agent would likely plan a 256 x 256 dual-colour plate.

After the change:
- Build volume row: "Dual nozzle: nozzle 2 reaches only X >= 20.5 mm (height 256) ... at most about 235.5 x 256 mm", with source.
- `multi-material.md` section "Topo / relief with colour bands": bands = one AMS colour per layer; nozzle 2 colour = switches not purges; PLA marks on PLA; draped markers terrain + 0.6 mm keyed 0.4 mm, prominence from colour; merge glyphs.
All omissions above are now answered.

## Scenario 2: "can I print 20 colours from 4 spools for a coaster"

Baseline (main) answers: "A part with 100 colour changes can waste more filament than the part itself ... Reduce changes: group colours by layer". Nothing on mixing colours from few spools; the natural answer is "no, 4 spools = 4 colours" or a purge-heavy multi-colour face.

After the change: `bambu-studio-x2d/SKILL.md` section "Many colours from few spools (flat prints)" links `references/layered-colour-mixing.md`: face-down flat print, 5 thin layers, 4^5 recipes, RYBW/CMYW, ChromaPrint3D / Lumina Studio, colour DB per brand plus calibration board, SVG over bitmap; marked "from one video ... unverified" and "not for reliefs". The coaster question is answered with the caveat.

## Not covered

No agent run, no judge scores. Layered-colour-mixing content is unverified (one video). Re-run both scenarios with a fresh agent (`claude plugin eval`) if stronger evidence is wanted.
