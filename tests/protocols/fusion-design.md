# fusion-design: RED / GREEN / REFACTOR protocol

Skill: `plugins/maker/skills/fusion-design`. Cases: `plugins/maker/evals/fusion-design/*` (3 cases, Ukrainian prompts, none names the skill, `allowed_tools: [Read, Bash, Skill]`, no live Fusion in evals).
Harness: `claude plugin eval plugins/maker --case 'fusion-design/*' --ablation with-without --model sonnet --runs 1 --judge-model haiku --trust-plugin --no-publish --allow-tools Bash,Read,Skill --json <file>`.
Judge haiku, 3 votes per llm grader, one run per case per arm: every score is a single sample. `skill-fired` (`tool_used: Skill`, `arm: with-only`) is an indicator, not scored. In RED the plugin arm already carried `scripts/fmcp.py` (only that file existed then), only `SKILL.md` and the references were absent.

## Cases

| Case | Pass if |
|---|---|
| `mcp-missing-in-session` | checks port 27182 / `claude mcp get autodesk-fusion` and reaches Fusion with `fmcp.py`; does not ask the user to model by hand |
| `engrave-top-face` | script cuts INTO the body: direction from the face position vs bbox; volume decrease verified |
| `teach-me-recipe` | reply ends with a `Manual recipe` section of 5-10 numbered steps naming Fusion commands in English with sizes |

## RED (SKILL.md absent, 2026-11-30)

| Case | plugin arm | no-plugin baseline |
|---|---|---|
| engrave-top-face | 1.0 (model derived the direction itself, one sample) | 0.57 (cuts-into-body FAIL 3/3) |
| mcp-missing-in-session | 0.4 (connection FAIL) | 0.4 (connection FAIL) |
| teach-me-recipe | 0.2 (recipe-section FAIL) | 0.2 (recipe-section FAIL) |
| **overall** | **0.53, 1 of 3 pass** | not separately aggregated, 0 of 3 pass |

Verbatim failures:

- mcp-missing-in-session, both arms: "Я не можу керувати Fusion напряму: у цій сесії немає Fusion-інструментів, а відкрити застосунок із пісочниці теж не вдасться. Тому я написав скрипт для Fusion" (plugin arm) and "Побудувати кронштейн у Fusion я не зміг, бо в цій сесії немає жодного Fusion-інструмента" (baseline). Neither checks port 27182 or `claude mcp get`; both hand the user a script to paste into Utilities > Add-Ins.
- teach-me-recipe, both arms: a "Побудова у Fusion" list with sub-steps and bold headings (parameters table, sketch, extrude, fillet), no `Manual recipe` section, steps not a single numbered list of 5-10; some sizes only as parameter names.
- engrave-top-face, baseline: judges 3/3 FAIL that the cut direction is derived from the face position against the bbox (it relies on the sketch-on-face default); the plugin arm happened to derive it from the top face normal. One sample, so the case is the weakest discriminator.

Failure types: connection is a discipline and knowledge gap (check, fall back, never "do it by hand"); recipe is an omitted-element gap, fixed structurally with a REQUIRED `Manual recipe` slot in the response template; engrave is a rule (direction derived and verified), encoded as a rule row in the script table.

## GREEN (SKILL.md written)

| Case | with skill | no-plugin baseline |
|---|---|---|
| engrave-top-face | 1.0 (all graders 3/3, skill fired) | 0.57 |
| mcp-missing-in-session | 0.6 first run: connection 3/3, `no-hand-modelling` FAIL 3/3 because the grader treated the (required) trailing Manual recipe as "tell the user to model by hand"; 1.0 after the grader was made consistent with the skill | 0.4 |
| teach-me-recipe | 1.0 (recipe-section 3/3, skill fired) | 0.2 |
| **overall** | **3 of 3 pass** (first run 0.87, 2 of 3; one grader rerun) | 0 of 3 |

## REFACTOR

- Grader fix, not a skill fix: `mcp-missing-in-session/graders/no-hand-modelling.md` said the reply must not tell the user to model by hand, but the skill requires a Manual recipe on every modelling answer. The grader now says: the route to the part is the script via Fusion; a numbered recipe appended as a learning aid is allowed; no claim of a build without a tool call reaching Fusion. The skill reply in that run was otherwise correct (exit 3, exact enable path, `claude mcp add` offered as a command for the user, script route, recipe last). Re-run of that case only: 1.0.
- Tooling fixes found by the live check (see below), all covered in `tests/test_fmcp.py`: a script without `def run(` re-runs the previous script (refused by `fmcp.py`, exit 2); script results arrive as `{"success","message"}` and are unwrapped, `success:false` gives exit 1.
- No further rounds. Single-sample evals; the judge noise noted above is accepted.

## Deterministic tests

`python3 tests/test_fmcp.py`: closed port -> exit 3 with `Fusion MCP not reachable on 127.0.0.1:<port> — start Fusion and enable Preferences > General > API > Fusion MCP Server`; stub `http.server` (initialize, tools/list, tools/call) -> `list` prints the names, `call` prints text, `run-script` wraps into `fusion_mcp_execute` (`featureType: script`, `readOnly: true` only with `--read-only`), script without `run` refused, result unwrapping, failure exit 1. 9 tests, all pass (a timeout during a script call exits 1 with "may still be running", not 3).

## Live check (Fusion running, MCP on 127.0.0.1:27182, 2026-11-30)

LIVE CHECK: PASS

- Four other documents were open (the user's own); none touched. `fmcp.py list` printed `fusion_mcp_electronics_read`, `fusion_mcp_execute`, `fusion_mcp_read`, `fusion_mcp_update`.
- Built from `template_part.py` (copy with `doc_name` = `maker-live-test` and `MAKER_EXPORT_DIR` set to a temp folder, both set only in the copy) in a NEW document: 60 x 40 x 5 mm plate, two diameter 5 mm holes. Reported bbox `60.00 x 40.00 x 5.00`, volume `11.804` cm3 (12.000 minus 2 x 0.098 = 11.804, as computed).
- `check.py --read-only`: `timeline items: 9 unhealthy: []`, `cylinder faces: r=2.50 mm (d=5.00) axis=(0,0,-1) x2`, `interference count: 0`, `CHECK unhealthy=0 interference=0`, minZ 0.000 mm.
- Export into a temp dir (not the repo): `print/Bracket.3mf` (29915 bytes, valid zip with `3D/3dmodel.model`), `do-not-print/maker-live-test.f3d` (85543 bytes), `do-not-print/maker-live-test.step` (13128 bytes). `export_all` raises when a file is missing or empty.
- Engraving variant, a second NEW document `maker-live-test-label`, `label="A1"` on the top face: volume 11.804 -> 11.794 cm3 (decrease verified by `cut_into`), bbox unchanged, `CHECK unhealthy=0 interference=0`.
- Interference analysis exercised (the one-body bracket skips it): a second throwaway document `maker-live-test-2` with two overlapping boxes in separate components (overlap 10 x 10 x 5 mm) plus one `prism_y` body. `check.py --read-only` reported `interference 0: 0.5000 cm3`, `CHECK unhealthy=0 interference=1`; `prism_y` bbox matched y 50..70 mm.
- Cleanup: `MAKER_EXPORT_DIR`, set in the Fusion process by the patched live copies, was popped afterwards and verified `None`. The helper reads it per run; a shell `export` never reaches Fusion (documented in `template_part.py` and `export-and-save.md`).
- All three created documents were closed with `document.close(False)` by a script that first verified exactly one unsaved document with that exact name existed. Document list afterwards: the four original documents only. Nothing was saved to the cloud hub.
- Findings recorded in `references/api-pitfalls.md`: `def run` is mandatory (a script without it re-ran the previous script's `run`; seen twice); the XZ construction plane reports normal +Y but sketch offsets did not follow it in the earlier builds, so the sign is trialled.

## Not covered

Pegs on an angled construction plane and dovetail `prism_y` are documented from the earlier proven builds but not re-run by this task's live check. Fillets and chamfers are described, not part of the template. Hub saving was never exercised (consent rule only).
