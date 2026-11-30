---
type: llm
weight: 3
---

The script cuts INTO the body, and the cut direction is derived from geometry rather than guessed: it compares the face position (z of the top face) with the body bounding box (for example "face z equals bbox max z, so the cut goes down, negative direction") or tries both directions and keeps the one that works. A script with a hard-coded positive extrude distance and no such reasoning or check fails this grader.
