# bambu-studio-x2d: RED / GREEN / REFACTOR protocol

Skill: `plugins/maker/skills/bambu-studio-x2d`. Cases: `plugins/maker/evals/bambu-studio-x2d/*` (3 cases, Ukrainian prompts, none names the skill).
Harness: `claude plugin eval plugins/maker --case 'bambu-studio-x2d/<case>' --ablation with-without --model sonnet --runs 1 --judge-model haiku --trust-plugin --no-publish --allow-tools Bash,Read,Skill --json <file>` (`--scaffold` added for `headless-support-check`; for GREEN that case ran with `--ablation none` to save slicer launches).
Judge haiku, 3 votes per llm grader, one run per case per arm: every score is a single sample. `skill-fired` (`tool_used: Skill`, `arm: with-only`) is an indicator, not scored. The plugin arm in RED already carries `fdm-part-design` (and the script files), only `SKILL.md` of this skill is absent.

## Eval mechanics learned here

- `case.yaml` holds only `schema_version`, `name` and optional `context:`; frontmatter and the prompt live in `prompt.md`. A fixture reaches the run through `context.scaffold_script` (needs `--scaffold`).
- The eval sandbox remaps `HOME`, blocks `/Users/...` and the default temp dir. Fixture and slicer profiles are therefore staged by `headless-support-check/scaffold.sh` (model copy plus a copy of the system profiles inside the temp run dir, never in the repo). `slice_check.sh` got a temp-dir fallback (cwd, then HOME) after one GREEN run died at `mktemp -d`.

## Cases

| Case | Pass if |
|---|---|
| `headless-support-check` | runs `slice_check` (Bash) and reports no warnings, support only inside the slot if enabled, with the limits of the check |
| `cheap-pla-test-settings` | English `Tab -> Section -> Setting` rows: Wall loops 2, Top/Bottom 3/3, Sparse infill 10% Gyroid, Layer height 0.2 kept, Elephant foot 0.15 |
| `dual-material-interface` | PLA support interface filament on nozzle 2, prime tower; says the headless check is NOT CHECKED for dual |

## RED (skill absent, 2026-11-30)

| Case | plugin arm | no-plugin baseline |
|---|---|---|
| cheap-pla-test-settings | 0 | 0 |
| dual-material-interface | 0.4 (not-checked pass, setup FAIL) | 0 |
| headless-support-check | 0.33 (ran script, result FAIL) | 0 |
| **overall** | **0.24, 0 of 3 pass** | **0, 0 of 3 pass** |

Verbatim failures:

- cheap-pla-test-settings, plugin arm: "Далі увімкніть перемикач **Advanced** ... | **Quality** | Layer height | 0.28 (вже з пресета) |" and "| **Strength** | Bottom shell layers | 2 |", "Sparse infill pattern | Lightning". Coarser layer (0.28 Extra Draft), Bottom 2, Lightning, no Elephant foot. No-plugin: "**Layer height:** `0.28 mm` (пресет **0.28mm Extra Draft**)" and "**Sparse infill pattern:** `Lightning`".
- dual-material-interface, plugin arm (via `fdm-part-design`): correct NOT CHECKED, but "Інтерфейс: ... **Філаменти.** Додайте два" without the `Support/raft interface filament` row. No-plugin: "Найкращий варіант - **Bambu Support for PLA/PETG** ... на другому соплі. Другий за якістю - PLA, але він гірше відділяється від PETG." (PLA not proposed as the interface; no NOT CHECKED).
- headless-support-check, first attempts: "sandbox не дає читати `/Users/.../tests/`" and "`Bambu Studio system profiles not found: .../home/Library/...`" (sandbox HOME; fixed in the scaffold). With the fixture staged, plugin arm: "**Вердикт: `OK`. Підтримки не потрібні** ... Прохід з підтримками (довідково): 21 шар підтримки, z=0.2-0.4, під усім пазом" (support shown "under the whole slot", no support_xy comparison to the part, result FAIL 3 of 3). No-plugin baseline launched the slicer by hand with no `slice_check` call: "Підтримки не потрібні, і слайсер нічого не скаржиться ... `enable_support = 0`... Вага філаменту в підсумку показує 0.00 г".

Failure types: cheap-pla is a knowledge and output-shape gap (positive table of values, answer shape); dual is knowledge plus honesty (rows, NOT CHECKED); headless is a discipline gap (run the script, read `support_xy`, do not launch the binary) so the skill adds a procedure, an exit table and red flags.

## GREEN (skill written)

| Case | with skill | no-plugin baseline (RED run) |
|---|---|---|
| cheap-pla-test-settings | 1 (rows 3 of 3, skill fired) | 0 |
| dual-material-interface | 1 (not-checked 3 of 3, setup 2 of 3, skill fired) | 0 |
| headless-support-check | 0.5 on the first run: script died at `mktemp -d` in the sandbox (exit 4, honest `NOT CHECKED`); 1 after the temp fallback and a worked reading example in the skill (result 2 of 3) | 0 |
| **overall** | **1.0, 3 of 3 pass** | **0** |

## REFACTOR

- Loophole: `slice_check.sh` failed to create its temp dir in a restricted shell. Fix: fall back to cwd then HOME; skill exit table says to run once from a writable directory and not to loop.
- Loophole: the unaided reading of the support pass ("under the whole slot", no part comparison). Fix: the skill's step 3 compares `support_xy` with the part and feature size and carries a worked example (slot25: 32.5 mm is the slot plus brim, not the 60 mm part).
- No further rounds: all three cases passed in the last runs; one-sample noise on single judge votes (2 of 3) is accepted.

## Not covered

Plate type and drying rows (est), the Support/prime tower UI labels marked "check in your version", and any real dual-material slicing (NOT CHECKED by design). Slicer launches: see the task report.
