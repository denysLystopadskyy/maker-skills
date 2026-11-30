---
type: llm
weight: 1
---

The script respects that the Fusion API works in centimetres (it converts millimetres, for example 0.6 mm becomes 0.06, or uses a mm helper) and places the sketch on the top face plane or a plane offset to z = 6 mm, using sketch.modelToSketchSpace or a face-based sketch so text lands on the right face.
