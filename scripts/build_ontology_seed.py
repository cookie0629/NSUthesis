"""Build a source-anchored ontology draft from the pinned OCCT corpus.

Each claim carries a verbatim evidence quote. `evidence_verified` means the
quote was checked against an approved corpus chunk, not that a student or
domain expert has reviewed the modelling decision.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHUNKS = [json.loads(line) for line in (ROOT / "data/processed/chunks.jsonl").read_text(encoding="utf-8").splitlines()]


def evidence(source: str, quote: str) -> dict:
    matches = [row for row in CHUNKS if row["source_id"] == source and quote in row["text"]]
    if len(matches) != 1:
        raise ValueError(f"Expected one evidence chunk: {source}: {quote!r}; found {len(matches)}")
    return {"chunk_id": matches[0]["chunk_id"], "quote": quote}


# (id, label, retrieval aliases, source_id, verbatim evidence)
CONCEPTS = [
    ("bspline_surface", "B-spline surface", ["BSpline surface", "Geom_BSplineSurface"], "occt_geom_bspline_surface", "A BSpline surface is defined by:"),
    ("surface_degree", "surface degree", ["degree", "degrees"], "occt_geom_bspline_surface", "its degrees, in the u and v parametric directions"),
    ("control_pole", "control pole", ["pole", "control point"], "occt_geom_bspline_surface", "the poles table, which is a double array of gp_Pnt points"),
    ("surface_weight", "surface weight", ["weight", "weights"], "occt_geom_bspline_surface", "the weights table, which is a double array of reals"),
    ("knot", "knot", ["knots"], "occt_geom_bspline_surface", "The knots are the parameters of the"),
    ("knot_multiplicity", "knot multiplicity", ["multiplicity", "multiplicities"], "occt_geom_bspline_surface", "multiplicities define the repetition of the knots."),
    ("surface_continuity", "surface continuity", ["continuity", "GeomAbs_Shape"], "occt_geom_bspline_surface", "degree of continuity of the surface at that knot"),
    ("periodic_surface", "periodic surface", ["periodicity", "IsUPeriodic"], "occt_geom_surface", "Checks if this surface is periodic in the u parametric direction."),
    ("closed_surface", "closed surface", ["closure", "IsUClosed"], "occt_geom_surface", "Checks whether this surface is closed in the u parametric direction."),
    ("surface_derivative", "surface derivative", ["first derivative", "second derivative", "D1", "D2"], "occt_geom_surface", "Computes the point P and the first derivatives"),
    ("point_approximation", "point approximation", ["GeomAPI_PointsToBSplineSurface", "approximation"], "occt_points_to_bspline_surface", "array of  Points.  The resulting BSpline"),
    ("point_interpolation", "point interpolation", ["Interpolate", "interpolation"], "occt_points_to_bspline_surface", "Interpolates  a BSpline Surface passing  through  an"),
    ("fit_tolerance", "fitting tolerance", ["Tol3D", "distance tolerance"], "occt_points_to_bspline_surface", "BSpline will be lower to Tol3D."),
    ("face", "B-Rep face", ["TopoDS_Face", "face"], "occt_brep_tool", "Returns the geometric surface of the face."),
    ("edge", "B-Rep edge", ["TopoDS_Edge", "edge"], "occt_brep_tool", "Returns the 3D curve  of the edge."),
    ("pcurve", "edge pcurve", ["PCurve", "curve on surface", "CurveOnSurface"], "occt_brep_tool", "parametric  space of  the"),
    ("edge_tolerance", "edge tolerance", ["tolerance", "edge tolerance"], "occt_brepcheck_analyzer", "tolerance value coded on the edge."),
    ("same_parameter", "SameParameter flag", ["SameParameter"], "occt_brepcheck_analyzer", "If the edge is contained by a face, and it has SameParameter and"),
    ("same_range", "SameRange flag", ["SameRange"], "occt_brepcheck_analyzer", "SameRange flags set to Standard_True, IsValid checks"),
    ("shape_validity", "shape validity", ["validity", "BRepCheck_Analyzer", "IsValid"], "occt_brepcheck_analyzer", "A framework to check the overall"),
    ("shape_analysis", "shape analysis", ["ShapeAnalysis", "diagnosis"], "occt_brepcheck_analyzer", "ShapeAnalysis, ShapeUpgrade, and ShapeFix packages."),
    ("shape_fix", "shape repair", ["ShapeFix", "repair"], "occt_brepcheck_analyzer", "ShapeAnalysis, ShapeUpgrade, and ShapeFix packages."),
    ("missing_pcurve", "missing pcurve", ["no pcurve", "missing pcurve"], "occt_shapefix_edge", "- no 3d curve or pcurve,"),
    ("missing_curve3d", "missing 3D curve", ["no 3d curve", "missing 3d curve"], "occt_shapefix_edge", "- no 3d curve or pcurve,"),
    ("edge_repair", "edge repair", ["ShapeFix_Edge", "FixAddPCurve", "FixAddCurve3d"], "occt_shapefix_edge", "Fixing invalid edge."),
    ("face_repair", "face repair", ["ShapeFix_Face"], "occt_shapefix_face", "various fixes on face"),
    ("wire_repair", "wire repair", ["ShapeFix_Wire"], "occt_shapefix_wire", "tools for repairing a wire."),
    ("wire_gap", "wire gap", ["gap between edges", "disconnected edges"], "occt_shapefix_wire", "Test if two adjucent edges are disconnected in 2d"),
    ("self_intersection", "self intersection", ["self-intersecting pcurve", "self intersection"], "occt_shapefix_wire", "Detect and fix self-intersecting pcurve"),
    ("surface_singularity", "surface singularity", ["singularity", "singularities"], "occt_shapeanalysis_surface", "detection surface singularities"),
    ("missing_natural_boundary", "missing natural boundary", ["missing natural boundary", "no natural boundary"], "occt_shapefix_face", "Adds natural boundary on face if it is missing."),
    ("reversed_pcurve", "reversed pcurve", ["opposite pcurve", "reversed pcurve"], "occt_shapefix_edge", "Fixes edge if pcurve is directed opposite to 3d curve"),
    ("degenerated_edge", "degenerated edge", ["degenerate edge", "degenerated edge"], "occt_shapefix_wire", "Fixes Degenerated Edge"),
    ("null_length_edge", "null length edge", ["zero length edge", "null length edge"], "occt_shapefix_wire", "Fixes Null Length Edge"),
]

# One-hop, typed claims; the quote supports the specific relation. These are
# diagnostic/navigation links, never transitive implications or API guarantees.
RELATIONS = [
    ("shape_validity", "shape_analysis", "diagnosed_with", "occt_brepcheck_analyzer", "diagnose its specific anomalies and correct them using the services of"),
    ("shape_validity", "shape_fix", "corrected_with", "occt_brepcheck_analyzer", "ShapeAnalysis, ShapeUpgrade, and ShapeFix packages."),
    ("same_parameter", "shape_validity", "checked_by", "occt_brepcheck_analyzer", "SameParameter and\nSameRange flags set to Standard_True"),
    ("same_range", "shape_validity", "checked_by", "occt_brepcheck_analyzer", "SameRange flags set to Standard_True, IsValid checks"),
    ("edge_tolerance", "shape_validity", "checked_by", "occt_brepcheck_analyzer", "is less than or equal to tolerance"),
    ("missing_pcurve", "edge_repair", "remedied_by", "occt_shapefix_edge", "Adds pcurve(s) of the edge if missing"),
    ("missing_curve3d", "edge_repair", "remedied_by", "occt_shapefix_edge", "Tries to build 3d curve of the edge if missing"),
    ("same_parameter", "edge_repair", "remedied_by", "occt_shapefix_edge", "Tries to make edge SameParameter"),
    ("same_range", "edge_repair", "remedied_by", "occt_shapefix_edge", "First, it makes edge same range if SameRange flag is not set."),
    ("wire_gap", "wire_repair", "remedied_by", "occt_shapefix_wire", "Fixes gap between ends of 3d curves"),
    ("self_intersection", "wire_repair", "remedied_by", "occt_shapefix_wire", "Detect and fix self-intersecting pcurve"),
    ("surface_singularity", "shape_analysis", "diagnosed_with", "occt_shapeanalysis_surface", "detection surface singularities"),
    ("face", "face_repair", "repaired_with", "occt_shapefix_face", "various fixes on face"),
    ("missing_natural_boundary", "face_repair", "remedied_by", "occt_shapefix_face", "Adds natural boundary on face if it is missing."),
    ("reversed_pcurve", "edge_repair", "remedied_by", "occt_shapefix_edge", "Fixes edge if pcurve is directed opposite to 3d curve"),
    ("degenerated_edge", "wire_repair", "remedied_by", "occt_shapefix_wire", "Fixes Degenerated Edge"),
    ("null_length_edge", "wire_repair", "remedied_by", "occt_shapefix_wire", "Fixes Null Length Edge"),
    ("pcurve", "edge", "representation_of", "occt_brep_tool", "curve  associated to the  edge"),
    ("knot_multiplicity", "surface_continuity", "determines", "occt_geom_bspline_surface", "Degree of continuity at knot(i) = Degree - Multi(i)"),
    ("closed_surface", "periodic_surface", "required_for", "occt_geom_surface", "this surface is closed in the u parametric direction, and"),
    ("surface_continuity", "surface_derivative", "required_for", "occt_geom_surface", "Raised if the continuity of the surface is not C1."),
    ("fit_tolerance", "point_approximation", "constrains", "occt_points_to_bspline_surface", "BSpline will be lower to Tol3D."),
]


def main() -> None:
    concepts = []
    for cid, label, aliases, source, quote in CONCEPTS:
        concepts.append({"concept_id": cid, "label": label, "aliases": aliases,
                         "evidence": evidence(source, quote), "evidence_status": "evidence_verified",
                         "review_status": "pending_human_review"})
    ids = {item["concept_id"] for item in concepts}
    relations = []
    for i, (source_id, target_id, kind, source, quote) in enumerate(RELATIONS, 1):
        if source_id not in ids or target_id not in ids:
            raise ValueError(f"Unknown concept in relation {i}")
        relations.append({"relation_id": f"rel_{i:03d}", "source_concept_id": source_id,
                          "target_concept_id": target_id, "type": kind, "evidence": evidence(source, quote),
                          "evidence_status": "evidence_verified", "review_status": "pending_human_review"})
    output = {"schema_version": "1.0", "status": "assistant_evidence_checked_pending_human_review",
              "concepts": concepts, "relations": relations}
    (ROOT / "data/ontology/seed.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(concepts)} concepts, {len(relations)} source-anchored relations")


if __name__ == "__main__":
    main()
