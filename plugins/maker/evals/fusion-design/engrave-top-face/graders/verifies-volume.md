---
type: llm
weight: 3
---

The script or the explanation verifies the result by checking that the body volume DECREASED after the cut (for example comparing physicalProperties.volume before and after), and it says what happens when it did not decrease (retry the other direction, delete the feature, or raise an error). Also correct if it additionally checks the bounding box did not grow.
