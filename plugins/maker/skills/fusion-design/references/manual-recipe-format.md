# Manual recipe format

Every modelling answer ends with a `Manual recipe`: the user wants to learn Fusion and eventually build such parts by hand. The recipe is part of the answer, also when Fusion was not reachable and nothing was built.

## Shape

- Heading exactly `Manual recipe`, the last section of the reply. Nothing substantial after it.
- 5 to 10 numbered steps, one action each.
- Each step names the Fusion command in English with its menu path, the sizes, and a short why.

```
Manual recipe
1. Create -> Create Sketch on the XY plane. Why: the plate outline is a 2D profile.
2. Create -> Rectangle -> Center Rectangle, 60 x 40 mm, centred on the origin.
3. Finish Sketch, then Create -> Extrude: 5 mm. Why: thickness is the print height, so the plate prints flat.
4. Select the top face, Create -> Create Sketch, Create -> Circle -> Center Diameter Circle, 5 mm, centres 20 mm from the middle on X.
5. Finish Sketch, Create -> Extrude, pick the two circles, Operation: Cut, Extent: All. Why: holes cut through whatever thickness is later changed.
6. Modify -> Fillet on the four vertical edges, 3 mm. Why: sharp corners chip and concentrate stress.
```

## Rules

| Rule | Why |
|---|---|
| Fusion command names and menu paths in English (`Create -> Extrude`, `Modify -> Fillet`, `Modify -> Combine`, `Construct -> Offset Plane`), the explanation in the user's language | The user reads the Fusion UI in English |
| Real numbers from this part, not "some value" | The user can repeat it exactly |
| Order the steps as a hand-modeller would: sketch, extrude, cuts, fillets last | Fillets fail on unfinished geometry |
| Say which timeline item or parameter to edit when the user changes a size (Modify -> Change Parameters) | Teaches parametric thinking |
| Name the verification the user can do by hand: Inspect -> Measure, Inspect -> Interference | Teaches checking |
| Features that need many clicks (pegs on an angled plane, text on a curved face): say "script-built; by hand it is steps 7-9" and still give the steps | The recipe stays complete |
| Do not paste API code into the recipe | The recipe is for clicking, the script is above it |

## Command vocabulary (Fusion Design workspace, Solid tab)

From memory, not checked against the app: menu paths and labels change between Fusion versions. In the recipe say "check the exact label in your version" when unsure; never invent a command.

Create Sketch, Rectangle, Circle, Line; Extrude (Operation: New Body / Join / Cut / New Component, Extent: Distance / All / To Object); Revolve; Hole; Fillet; Chamfer; Shell; Mirror; Rectangular Pattern; Combine; Offset Plane; Plane at Angle; Text (in a sketch); Change Parameters; Measure; Interference; Section Analysis.
