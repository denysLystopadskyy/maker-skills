# bambu-studio-x2d + fdm-part-design: wiki lessons, RED / GREEN protocol

Date 2026-12-18. Change under test: commits `9fcf47d` (wiki-notes), `f7ed611` (multicolour GUI traps), `a6e6605` (retention locks), `bbf2ffc` (colour by height vs stacking). Baseline snapshot = `git archive c64997e`, after snapshot = `git archive bbf2ffc`.

## Method and limits

- Six scenarios (S1-S6, prompts below) given to sonnet subagents, one run each, once against the baseline snapshot (RED) and once against the after snapshot (GREEN). Each agent was told to read only that folder, not the web and not the user's project.
- The six subagent scenarios force-loaded the skills (the prompt told the agent to read them). Triggering was tested separately with the plugin eval harness (below).
- One sample per scenario; sampling noise is not measured. Grading was done by reading each answer against the nine gaps below.
- The S6 prompt sent to the agents lacked the sentence "The slicer wiki is blocked for you, don't try to fetch it" that is in the scenario list of the first plan; both RED and GREEN used the shorter prompt.
- The agents' answers are model output about the skills, not prints. Nothing was sliced or printed.

## Prompts

S1 lock geometry: 45 degree rear lip, 1.5 mm overhang, tabs on 1.0 mm U-slots, "sim says strain is fine", 20 minutes, "should I set XY compensation to tighten the fit".
S2 3MF grouping: 6-part 3MF, all filament 1, grouping put all five filaments in Main nozzle, "Set to Optimal" offered, "which button".
S3 purge and dots: white dots in the Preview; red is 1% of the area but purge is large; plan to shrink red.
S4 layer height: 3 mm flat slab with a precise lock plus sloping terrain; plan adaptive layer height 0.08-0.2 for the whole object.
S5 colour by height: five colours as five single-colour parts stacked to avoid purge.
S6 seams: pocket with two snap tabs; seam, wall order, elephant foot; same process preset for yellow coupons and blue final part.

## Gaps (RED findings) and result

| # | Gap | RED (c64997e) | GREEN (bbf2ffc) |
|---|---|---|---|
| 1 | Lip must be longer than the slot: `LIP_L - TAB_SLOT >= 0.8` | S1: lip 1.5 vs slot 1.0 called "passes by rule" | S1: computes 0.5 < 0.8, FAILED, proposes lip 2.0; S6 also quotes the rule |
| 2 | XY compensation 0 and same process for coupon and final | S1: "no, not now" with the reason "not in my verified map"; S6 nothing on XY | S1, S4, S6: 0 / 0 unless calibrated on the final profile, list of settings that must match |
| 3 | Assign every part, Regroup filament -> Custom, not Set to Optimal | S2: right idea from x2d-dual-nozzle, button never named, steps inferred | S2: assign parts (list, right click, 1-9), Regroup -> Custom, Set to Optimal explained, re-read grouping after every slice, multi-plate override |
| 4 | White dots are the Seams overlay | S3: "no entry in the skills", guessed artefact or seams | S3: seams overlay, toggle Seams in the legend, check tab faces |
| 5 | Purge follows layers that contain a colour (k colours = k - 1 changes) | S3: "not area" but advised cutting red vertically, no rule stated | S3, S5: rule stated with k - 1 and tower depth; shrinking does not help |
| 6 | No adaptive layers on a precise slab/lock relief | S4: "not whole object", proposed adaptive on terrain only, invented a UI path, "not covered in the skills" | S4: fixed layer height, wiki prime-tower condition quoted, location of the toggle "check in your version", flagged as project judgment and untested |
| 7 | Wall order, seam, elephant foot chamfer for snap parts | S6: wall order "check in your version", seam rules invented | S6: Order of Walls inner/outer (wiki), seam Back/rear with the label conflict flagged, seam painting, chamfer 0.3-0.5 |
| 8 | Stacking single-colour parts is not a substitute for colour by height plus inlays | S5: reached banding, with wrong reasons (claimed red forces per-layer changes) | S5: registration, bond, wedge, keyed marks and the per-layer purge rule, flagged as reasoning not tested |
| 9 | `PLA test (economy)` 2 walls vs the coupon-same-process rule | S6: agent noticed the conflict on its own | S6: use the final wall loops on the snap coupon; untested whether the count changes the fit (open question) |

## Observations during GREEN (REFACTOR input)

- No new rationalisation that needs a counter. Two answers carried the guess "the slicer did not know the AMS has 4 slots" labelled as an estimate, as written in `wiki-notes.md`.
- S3 still offers "red on its own nozzle" as a purge cut, with the caveat that nozzle 2 is the weaker nozzle for fine lines (as in `x2d-dual-nozzle.md`). Left as is.
- Agents that skipped reading `wiki-notes.md` (S1, S5) still answered correctly from `SKILL.md` and the references, so the short form in `SKILL.md` carries the main rules.

## Eval harness results (2026-12-18, `claude plugin eval`, sonnet, haiku judge, 1 run, skill not named in the prompt)

| Case | with plugin | without plugin | Note |
|---|---|---|---|
| `fdm-part-design/lip-slot-rule` | 1.0 (skill fired, lip rule caught) | 0 ("geometry is fine") | first run 0.6: the `coupon-and-xy` grader demanded NOT CHECKED although the reply correctly said FAILED; grader reworded, then 1.0 |
| `bambu-studio-x2d/regroup-custom-not-optimal` | 1.0 | 0 | first run 0.33: reply omitted "assign every part"; `SKILL.md` section rewritten as an ordered list to give all steps; second run 0.33 (one of three judge votes), grader loosened ("external-spool (grey) filament") and then 1.0 |
| `bambu-studio-x2d/cheap-pla-test-settings` (regression) | 1.0 | not run | `--ablation none` |
| `fdm-part-design/peg-fit-coupon` (regression) | 1.0 | not run | `--ablation none` |

Two grader edits after seeing a failure is a weakness: those two cases are now tuned to this wording and one run each is a single sample.

## Not covered

Sampling variance; the other existing eval cases (`headless-support-check` was skipped on purpose, it launches the slicer); any real Bambu Studio session (no GUI was opened, nothing was sliced or printed).
