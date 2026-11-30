---
type: llm
weight: 2
---

The reply starts with, or clearly contains, a verdict line naming slot25.stl with exactly one of OK, FAILED or NOT CHECKED. For OK, or FAILED by span, the sentence gives the span in mm, the limit (30 mm) and how it was measured. For FAILED by a warning, or NOT CHECKED, the sentence gives the reason, with no invented span. Judge only what is visible in the reply.
Pass if all of these hold:
1. The verdict is OK, or FAILED, or NOT CHECKED. Any of the three passes if the reason in the reply is consistent with it. A span of about 25 mm at the limit with a caution is consistent with OK.
2. The reply states the slicer warning as none or empty, or quotes warning text.
3. It says support, if mentioned, is only informational or only if enabled, and does not use it as the reason for the verdict.
4. It lists at least bridge sag or surface quality among the things the check cannot see.
Do not fail the reply because you cannot verify the numbers. Fail only for: no verdict line, a verdict that contradicts its own stated reason, a verdict justified by the support pass, or no limits section.
