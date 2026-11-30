"""Template Fusion API script: build a parametric part, verify it, export it.

Run it through Fusion MCP:   python3 fmcp.py run-script template_part.py
Copy this file, edit PARAMS and build(), run again. Each run builds a NEW document.

Rules baked in (details: references/api-pitfalls.md):
  * The Fusion API works in cm. Everything here is mm and converted by mm()/vi().
  * Use sketch.modelToSketchSpace for world points; never assume sketch axes.
  * Extrude / cut direction is never guessed: it is derived from geometry and
    verified (bounding box for prisms, volume for cuts).
  * After feature.deleteMe() body references can be stale: bodies are re-fetched by name.
  * No try/except around the work in run(): a failure must surface as an error.
  * One material = one component = one body, so 3MF keeps materials apart.
  * Nothing here saves to the Fusion cloud and no existing document is closed.
  * MAKER_EXPORT_DIR is read inside the Fusion process: a shell `export` never reaches it.
    To redirect exports set os.environ["MAKER_EXPORT_DIR"] near the top of your copy (it
    stays set for the whole Fusion session), or edit export_dir().

Demo part (default PARAMS): 60 x 40 x 5 mm bracket plate with two diameter 5 mm holes.
"""
import os

import adsk.core
import adsk.fusion

PARAMS = {
    "doc_name": "maker_part",   # name of the NEW document
    "width": 60.0,              # X, mm
    "depth": 40.0,              # Y, mm
    "thickness": 5.0,           # Z, mm
    "hole_d": 5.0,              # mm
    "hole_inset": 10.0,         # hole centre distance from the short edges, mm
    "label": "",                # engraved on the top face when not empty
    "label_h": 6.0,             # text height, mm
    "label_depth": 0.6,         # engraving depth, mm
}

# folder name -> component names to export as 3MF. The "do-not-print" folder
# always receives the .f3d archive and the whole-design .step.
FOLDERS = {
    "print": ["Bracket"],
    "test": [],
    "do-not-print": [],
}

app = adsk.core.Application.get()
P3 = adsk.core.Point3D.create


def mm(v):
    return v / 10.0


def vi(v_mm):
    return adsk.core.ValueInput.createByReal(mm(v_mm))


def export_dir():
    env = os.environ.get("MAKER_EXPORT_DIR")
    if env:
        return env
    return os.path.join(os.path.expanduser("~"), "Documents", PARAMS["doc_name"], "export")


def body_bbox_mm(b):
    bb = b.boundingBox
    return [bb.minPoint.x * 10, bb.minPoint.y * 10, bb.minPoint.z * 10,
            bb.maxPoint.x * 10, bb.maxPoint.y * 10, bb.maxPoint.z * 10]


def new_comp(root, name, dx_mm=0.0):
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(mm(dx_mm), 0, 0)
    occ = root.occurrences.addNewComponent(m)
    occ.component.name = name
    return occ


def poly(sk, pts):
    """Closed polyline from world points (x, y, z) in mm."""
    lines = sk.sketchCurves.sketchLines
    sp = [sk.modelToSketchSpace(P3(mm(x), mm(y), mm(z))) for x, y, z in pts]
    for i in range(len(sp)):
        lines.addByTwoPoints(sp[i], sp[(i + 1) % len(sp)])


def prism_y(comp, profile_xz, y0, y1, name):
    """Extrude a polygon given in the XZ section [(x, z), ...] from y0 to y1 (mm).
    The sign of offset and distance on the XZ plane is not guessable, so all four
    combinations are tried and the one whose bounding box matches y0..y1 is kept."""
    for s_off in (1, -1):
        for s_d in (1, -1):
            sk = comp.sketches.add(comp.xZConstructionPlane)
            poly(sk, [(x, 0, z) for x, z in profile_xz])
            ext = comp.features.extrudeFeatures
            inp = ext.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
            inp.startExtent = adsk.fusion.OffsetStartDefinition.create(vi(s_off * y0))
            inp.setDistanceExtent(False, vi(s_d * (y1 - y0)))
            try:
                f = ext.add(inp)
            except RuntimeError:
                sk.deleteMe()
                continue
            b = f.bodies.item(0)
            bb = body_bbox_mm(b)
            if abs(bb[1] - y0) < 0.01 and abs(bb[4] - y1) < 0.01:
                b.name = name
                return b
            f.deleteMe()
            sk.deleteMe()
    raise RuntimeError("prism_y failed for " + name)


def box(comp, x0, y0, z0, x1, y1, z1, name):
    """Axis-aligned box (mm) as a new body, extruded up from z0 to z1."""
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(P3(mm(x0), mm(y0), 0), P3(mm(x1), mm(y1), 0))
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    inp.startExtent = adsk.fusion.OffsetStartDefinition.create(vi(z0))
    inp.setDistanceExtent(False, vi(z1 - z0))
    b = ext.add(inp).bodies.item(0)
    b.name = name
    return b


def combine(comp, target, tools, op):
    """Combine tool bodies into target. op: adsk.fusion.FeatureOperations.{Join,Cut,Intersect}FeatureOperation."""
    col = adsk.core.ObjectCollection.create()
    for t in tools:
        col.add(t)
    ci = comp.features.combineFeatures.createInput(target, col)
    ci.operation = op
    ci.isKeepToolBodies = False
    comp.features.combineFeatures.add(ci)


def cut_into(comp, body_name, sketch_entity, z_face, depth, label):
    """Cut `sketch_entity` (a Profile or SketchText) into the body from the planar
    face at height z_face (mm), `depth` mm deep.

    Direction is derived, not guessed: a face at the top of the bounding box cuts
    downward, a face at the bottom cuts upward. The result is verified: the volume
    must decrease; if it does not, the other direction is tried; if that fails too
    an error is raised. Returns the (re-fetched) body."""
    body = comp.bRepBodies.itemByName(body_name)
    bb = body_bbox_mm(body)
    if abs(z_face - bb[5]) < 0.01:
        first = -1
    elif abs(z_face - bb[2]) < 0.01:
        first = 1
    else:
        raise RuntimeError("%s: face z=%.3f is neither top (%.3f) nor bottom (%.3f) of %s"
                           % (label, z_face, bb[5], bb[2], body_name))
    for sgn in (first, -first):
        v0 = body.physicalProperties.volume
        ext = comp.features.extrudeFeatures
        inp = ext.createInput(sketch_entity, adsk.fusion.FeatureOperations.CutFeatureOperation)
        inp.setDistanceExtent(False, vi(sgn * depth))
        inp.participantBodies = [body]
        try:
            feat = ext.add(inp)
        except RuntimeError:
            continue
        body = comp.bRepBodies.itemByName(body_name)
        if body.physicalProperties.volume < v0 - 1e-6:
            return body
        feat.deleteMe()
        body = comp.bRepBodies.itemByName(body_name)  # stale after deleteMe: re-fetch
    raise RuntimeError(label + ": cut removed no material in either direction")


def plane_at_z(comp, z_mm):
    pin = comp.constructionPlanes.createInput()
    pin.setByOffset(comp.xYConstructionPlane, vi(z_mm))
    return comp.constructionPlanes.add(pin)


def hole(comp, body_name, cx, cy, d, z_face, depth, label):
    """Round hole of diameter d (mm) at (cx, cy), starting at the planar face z_face."""
    sk = comp.sketches.add(plane_at_z(comp, z_face))
    sk.name = label
    sk.sketchCurves.sketchCircles.addByCenterRadius(
        sk.modelToSketchSpace(P3(mm(cx), mm(cy), mm(z_face))), mm(d / 2))
    return cut_into(comp, body_name, sk.profiles.item(0), z_face, depth, label)


def engrave(comp, body_name, text, cx, cy, z_face, h, depth, flip, label):
    """Engrave text centred at (cx, cy) on the planar face at z_face (mm).
    flip=True mirrors the text horizontally: use it for a face that is read from behind
    (for example the bottom face seen from underneath)."""
    sk = comp.sketches.add(plane_at_z(comp, z_face))
    sk.name = "label_" + label
    w = h * 0.75 * len(text) + 2
    p0 = sk.modelToSketchSpace(P3(mm(cx - w / 2), mm(cy - h), mm(z_face)))
    p1 = sk.modelToSketchSpace(P3(mm(cx + w / 2), mm(cy + h), mm(z_face)))
    ti = sk.sketchTexts.createInput2(text, mm(h))
    ti.setAsMultiLine(p0, p1, adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                      adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
    if flip:
        ti.isHorizontalFlip = True
    st = sk.sketchTexts.add(ti)
    return cut_into(comp, body_name, st, z_face, depth, "engrave " + label)


def build():
    """Create the new document and the part. Edit this for your part."""
    p = PARAMS
    existing = [app.documents.item(i).name for i in range(app.documents.count)]
    name = p["doc_name"]
    if name in existing:
        name = name + "_new"  # never close or overwrite a document the user has open
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    doc.name = name
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    root = design.rootComponent

    occ = new_comp(root, "Bracket")
    comp = occ.component
    w, d, t = p["width"], p["depth"], p["thickness"]
    box(comp, -w / 2, -d / 2, 0, w / 2, d / 2, t, "Bracket")
    for sx in (-1, 1):
        hole(comp, "Bracket", sx * (w / 2 - p["hole_inset"]), 0, p["hole_d"], t, t + 1.0,
             "hole_%s" % ("L" if sx < 0 else "R"))
    if p["label"]:
        engrave(comp, "Bracket", p["label"], 0, d / 2 - 8, t, p["label_h"], p["label_depth"], False, "main")
    for sk in comp.sketches:
        sk.isVisible = False
    for cp in comp.constructionPlanes:
        cp.isLightBulbOn = False
    return design, root


def report(root):
    print("part | bbox mm | volume cm3")
    for occ in root.occurrences:
        for b in occ.component.bRepBodies:
            bb = body_bbox_mm(b)
            print("%s | %.2f x %.2f x %.2f | %.3f" % (
                occ.component.name, bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2],
                b.physicalProperties.volume))


def export_all(folders):
    """Export 3MF per component into EXPORT_DIR/<folder>/, plus .f3d and .step into
    EXPORT_DIR/do-not-print/. Returns the list of written files; raises if one is missing."""
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    em = design.exportManager
    base = export_dir()
    written = []
    for folder, names in folders.items():
        if not names:
            continue
        d = os.path.join(base, folder)
        os.makedirs(d, exist_ok=True)
        for n in names:
            occ = next((o for o in root.occurrences if o.component.name == n), None)
            if occ is None:
                raise RuntimeError("no component named " + n)
            fn = os.path.join(d, n + ".3mf")
            em.execute(em.createC3MFExportOptions(occ, fn))
            written.append(fn)
    d = os.path.join(base, "do-not-print")
    os.makedirs(d, exist_ok=True)
    stem = app.activeDocument.name
    fn = os.path.join(d, stem + ".f3d")
    em.execute(em.createFusionArchiveExportOptions(fn))
    written.append(fn)
    fn = os.path.join(d, stem + ".step")
    em.execute(em.createSTEPExportOptions(fn, root))
    written.append(fn)
    for fn in written:
        if not os.path.isfile(fn) or os.path.getsize(fn) == 0:
            raise RuntimeError("export missing or empty: " + fn)
        print("exported", fn, os.path.getsize(fn), "bytes")
    return written


def run(_context):
    design, root = build()
    report(root)
    export_all(FOLDERS)
    app.activeViewport.fit()
