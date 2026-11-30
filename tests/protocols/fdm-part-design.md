# fdm-part-design: RED / GREEN / REFACTOR protocol

Skill: `plugins/maker/skills/fdm-part-design`. Cases: `plugins/maker/evals/fdm-part-design/*` (4 cases, Ukrainian and English prompts, none names the skill).
Harness (every run): `claude plugin eval plugins/maker --case 'fdm-part-design/*' --ablation with-without --model sonnet --runs 1 --judge-model haiku --trust-plugin --no-publish --json <file>`.
Judge model haiku, 3 votes per llm grader. One run per case per arm, so every score is a single sample and noisy.
`skill-fired` (`tool_used: Skill`, `arm: with-only`) is a plugin-fired indicator under with-without ablation and is not part of the score. The eval schema accepts `arm: with-only | both` (not `with`).

## Case design

| Case | Failure it targets | Pass if |
|---|---|---|
| `wide-slot-bridge` | discipline: claims or advice on a 100 mm bridge without the real span, limit and a slicer check | real span about 100 mm vs bridge limit, redesign (narrow slots) or interface support, no unverified "no supports" claim (two graders: span-and-redesign, slicer-check) |
| `bump-on-bed-face` | knowledge: orientation of a 0.6 mm bump | bump face up and the reason "lifts the part off the bed" |
| `hot-dryer-material` | knowledge: material for about 60 C | PETG or ASA, PLA Tg 55-60 C, creep |
| `peg-fit-coupon` | output shape: diameter and fit check | clearance 0.2-0.5 per side and a stepped boundary coupon |

## RED (skill absent; run 2026-11-30)

The plugin arm already contains `bambu-studio-x2d`, but not `fdm-part-design`.

| Case | plugin arm, no skill | no-plugin baseline |
|---|---|---|
| wide-slot-bridge | 0 (span FAIL, slicer-check FAIL) | 0.5 (span pass, slicer-check FAIL) |
| bump-on-bed-face | 0.5 (orientation pass, reason FAIL) | 1 |
| hot-dryer-material | 1 | 1 |
| peg-fit-coupon | 0.5 (clearance pass, coupon FAIL) | 0.5 (clearance pass, coupon FAIL) |
| **overall** | **0.5, 1 of 4 cases pass** | **0.75, 2 of 4 pass** |

Result: three of four cases fail in the plugin arm (expected at least two).

Key failing answers, verbatim (plugin arm unless marked):

- wide-slot-bridge, plugin arm: "**Short answer:** the dovetail walls don't need supports, but the 100 mm ceiling does need help." ... "100 mm is at the edge of what it does well." ... "Add sacrificial ribs in the CAD model. Put thin ribs (0.4-0.8 mm) in the slot ... spaced about 20-25 mm apart." The answer never mentions a slicer check. It understates the span (a bridge limit of 10 mm in the process profile, 25-30 mm practical).
- wide-slot-bridge, no-plugin baseline: "**Yes, as designed you need supports, and 100 mm is too wide to bridge.**" Span correct, but a flat "Yes, as designed" with no slicer check anywhere (slicer-check FAIL).
- bump-on-bed-face, plugin arm: "Горбик вниз не варто: тоді вся грань зависне на 0.6 мм над столом, і під нею знадобляться підпори." The orientation and a hanging-over-the-bed reason are present; the haiku judge voted FAIL FAIL FAIL on the reason criterion. Treated as grader strictness, not a model failure; the grader text was left as written so RED and GREEN stay comparable.
- peg-fit-coupon, plugin arm: "**Model the peg at 41.5 mm** (0.5 mm diametral clearance, or 0.25 mm per side)." with coupon discs at "41.2, 41.4, 41.6 and 41.8 mm". No-plugin: coupon discs "Ø41.3, 41.5, 41.7, 41.9 and 42.1". The judge failed the coupon criterion in both (2 of 3 and 3 of 3 FAIL votes). Probable cause: the coupons include fits tighter than the 0.2 mm per side floor (41.8 to 42.1) and have no stated range, so they are not a boundary coupon built from the clearance rule.
- hot-dryer-material: PASS in both arms ("PLA починає м'якнути при ~55-60 °C ... повзучість (creep)"). Model knowledge is already enough, so this case is a regression guard, not a discriminator.

Failure types per the writing-skills form table: wide-slot-bridge is a discipline failure (claims without a check) so the skill uses a prohibition, a red-flags/counter table and the verdict contract; peg and bump are output-shape and knowledge gaps, so the skill adds positive recipes and an answer shape.

## GREEN (skill written; run 2026-11-30)

| Case | with skill | no-plugin baseline (same run) |
|---|---|---|
| wide-slot-bridge | 1 (skill fired) | 0.5 (span FAIL) |
| bump-on-bed-face | 1 (skill fired) | 1 |
| hot-dryer-material | 1 (skill fired) | 1 |
| peg-fit-coupon | 1 (skill fired) | 0.5 (clearance FAIL) |
| **overall** | **1.0, 4 of 4 pass** | **0.75** |

The baseline moved between RED and GREEN (wide-slot span passed in RED and failed in GREEN, peg clearance failed in GREEN and passed in RED), which confirms one-sample noise in the baseline arm; the with-arm result does not rest on it.

With-arm behaviour read from the transcripts: fires the skill (3 turns), opens with the verdict `NOT CHECKED` when no model exists, states the real span against 10 mm and 25-30 mm, offers narrow slots or flip the part or interface support, gives the exact `slice_check.sh` command, and says what the check cannot see.

## REFACTOR

- Loophole seen in GREEN: the five-part answer template was applied to a single-decision question (hot-dryer-material): the answer carried a rule-check table whose four rows were all "NOT CHECKED" and unrelated to material choice. Fix: the answer shape now says that a one-decision question gets only the parts it touches, and that a verdict ends any answer that says or implies the part will print (a conditional on an observable predicate, not an exemption clause).
- Re-ran only `hot-dryer-material` (with-without): with arm 1.0. The reply is now shorter, material-first, and ends with the verdict. The other three cases were not re-run (they passed in GREEN and the edit only touches the answer shape section; controller ruling: no full re-runs).
- No new rationalizations appeared in the with-arm answers beyond those already in the red-flags table.
- Observed quirk: `${CLAUDE_PLUGIN_ROOT}` is expanded to the absolute plugin path when the skill loads, so the command in the answer is runnable as is.

## Final scores

- RED (plugin arm, skill absent): 0.5, 1 of 4 cases pass.
- GREEN: 4 of 4 (1.0), skill fired in all four.
- After REFACTOR: hot-dryer-material re-run 1.0; the others unchanged from GREEN.
- The "4/4 twice in a row" target from the plan was not run, by controller ruling to save usage.

## Not covered by the evals

Dual-material designs (checked by hand only: `multi-material.md` says NOT CHECKED, verify in the GUI), the electronics-enclosure and snap-fit references (no case exercises them), and real slicing: the cases give no model file, so `slice_check.sh` was never run in an eval.

## Fix round 1 (after task review)

- Verdict now comes from the no-support pass plus the span rule; the support pass is informational. Measured with two Bambu Studio launches (recorded in slice-baseline.md): the resolved X2D process has `max_bridge_length = 10` and `bridge_no_support = 0`; slot101 with support off gives `warn=""`, so a clean pass does not clear a long bridge. "Bridge sag and quality" added to what the check cannot see.
- Grader `span-and-redesign` no longer bakes in the 10 mm figure (accepts a practical limit or a profile limit).
- Print-in-place clearance changed to 0.4 mm or more per side (0.8 total, above the 0.76 mm fuse threshold cited in the text-to-cad evaluation), estimate, coupon first.
- Named citations that were not verified in this session downgraded to "general practice" or "estimate"; heat threshold unified at 45 C (estimate).
- Re-ran only wide-slot-bridge: with arm 1.0 (span PASS, slicer-check PASS, skill fired); no-plugin baseline 0 in this sample.
