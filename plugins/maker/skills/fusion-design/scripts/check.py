"""Read-only health check for the active Fusion design. Run with:
    python3 fmcp.py run-script check.py --read-only
Reports: active document, timeline health, interference among all bodies,
per-body bounding box / volume / minZ, and cylindrical faces (holes and pegs)
grouped by radius and axis. Modifies nothing.

Last line: "CHECK unhealthy=<n> interference=<m>". Both must be 0 for a clean model,
except interference between bodies that are meant to overlap (state it if so).
Units: the API is in cm, everything printed here is mm.
"""
import adsk.core
import adsk.fusion


def run(_context):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    print("document:", app.activeDocument.name)

    # --- timeline health ---
    tl = design.timeline
    bad = []
    for i in range(tl.count):
        item = tl.item(i)
        if item.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
            bad.append((item.name, item.errorOrWarningMessage))
    print("timeline items:", tl.count, "unhealthy:", bad)

    # --- all bodies, with the component they live in ---
    bodies = []
    for b in root.bRepBodies:
        bodies.append((root.name + "/" + b.name, b))
    for occ in root.allOccurrences:
        for b in occ.bRepBodies:
            bodies.append((occ.name + "/" + b.name, b))

    print("bodies:", len(bodies))
    for label, b in bodies:
        bb = b.boundingBox
        mn, mx = bb.minPoint, bb.maxPoint
        print("  %s | bbox mm %.2f x %.2f x %.2f | volume %.3f cm3 | minZ %.3f mm" % (
            label, (mx.x - mn.x) * 10, (mx.y - mn.y) * 10, (mx.z - mn.z) * 10,
            b.physicalProperties.volume, mn.z * 10))

    # --- cylinders: holes (concave) and pegs (convex), grouped ---
    for label, b in bodies:
        groups = {}
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder):
                a = g.axis
                key = (round(g.radius * 10, 2), round(a.x, 3), round(a.y, 3), round(a.z, 3))
                groups[key] = groups.get(key, 0) + 1
        for (r, ax, ay, az), n in sorted(groups.items()):
            print("  %s cylinder faces: r=%.2f mm (d=%.2f) axis=(%.3f,%.3f,%.3f) x%d" % (
                label, r, 2 * r, ax, ay, az, n))

    # --- interference among all bodies ---
    n_int = 0
    if len(bodies) >= 2:
        col = adsk.core.ObjectCollection.create()
        for _, b in bodies:
            col.add(b)
        res = design.analyzeInterference(design.createInterferenceInput(col))
        n_int = res.count
        for i in range(res.count):
            print("  interference %d: %.4f cm3" % (i, res.item(i).interferenceBody.volume))
    print("interference count:", n_int)
    print("CHECK unhealthy=%d interference=%d" % (len(bad), n_int))
