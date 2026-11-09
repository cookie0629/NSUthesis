"""Prepare independent English test questions without executing retrieval."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# category, family, question, evidence need, independently identified source
QUESTIONS = [
    ("definition_api", "adaptor_restriction", "How does BRepAdaptor_Surface use a face and what does its Restriction flag change?", "Constructor contract for access to face geometry and restriction to face boundaries.", "occt_brepadaptor_surface"),
    ("definition_api", "makeface_hole", "Which MakeFace operation adds a wire as a hole, and what boundary condition must hold?", "BRepBuilderAPI_MakeFace Add(W) contract and its warning about crossing bounds.", "occt_brepbuilderapi_makeface"),
    ("definition_api", "findsurface_edges", "Which OCCT class finds a supporting surface through a set of edges, and how is success reported?", "BRepLib_FindSurface purpose and Found/Surface result contract.", "occt_breplib_find_surface"),
    ("definition_api", "convert_surface", "Which API approximates an existing surface as a BSpline surface within a tolerance?", "GeomConvert_ApproxSurface purpose and tolerance input.", "occt_geomconvert_approx_surface"),
    ("definition_api", "plate_constraints", "Which API constructs a plate surface from curve or point constraints?", "GeomPlate_BuildPlateSurface class purpose and accepted constraints.", "occt_geomplate_build_plate_surface"),
    ("definition_api", "surface_analysis_scope", "What additional operations does ShapeAnalysis_Surface provide beyond Geom_Surface?", "Documented singularity detection, spatial closure and point projection functions.", "occt_shapeanalysis_surface"),
    ("representation", "parametric_bounds", "How are the U and V bounds of a Geom_Surface obtained, including an unbounded direction?", "Geom_Surface Bounds API statement and infinite bound behavior.", "occt_geom_surface"),
    ("representation", "control_net_corners", "Which poles of a nonperiodic BSpline surface are its four parametric corners?", "Exact control net corner indices and nonperiodic qualification.", "occt_geom_bspline_surface"),
    ("representation", "knot_storage", "How are the two knot sequences of Geom_BSplineSurface organised by parametric direction?", "Two increasing sequences without repetition, one per direction.", "occt_geom_bspline_surface"),
    ("representation", "adaptor_surface_type", "What geometric surface types can BRepAdaptor_Surface report?", "GetType API enumeration of supported surface classes.", "occt_brepadaptor_surface"),
    ("representation", "face_wire_restriction", "How can a wire restrict a face built on a nonplanar surface?", "MakeFace surface and wire construction contract, including wire-on-surface condition.", "occt_brepbuilderapi_makeface"),
    ("representation", "edge_pcurve_space", "What does CurveOnSurface return for an edge in a face, and when may the curve be absent?", "BRep_Tool CurveOnSurface contract, parameter range and NULL possibility.", "occt_brep_tool"),
    ("fitting", "approx_segments", "Which maximum segment and degree parameters constrain GeomConvert_ApproxSurface?", "Constructor parameters MaxSegments, MaxDegU and MaxDegV.", "occt_geomconvert_approx_surface"),
    ("fitting", "plate_initial_surface", "What happens when GeomPlate_BuildPlateSurface has no initial surface loaded?", "Initial surface loading and automatic construction behavior.", "occt_geomplate_build_plate_surface"),
    ("fitting", "plate_angle_tolerance", "Which tolerance controls the largest angle between a plate constraint and target surface?", "GeomPlate_BuildPlateSurface TolAng meaning and stated default.", "occt_geomplate_build_plate_surface"),
    ("fitting", "edge_surface_distance", "How does BRepLib_FindSurface use edge tolerances and report the distance to the found surface?", "Null tolerance behavior and Tolerance method result.", "occt_breplib_find_surface"),
    ("fitting", "surface_approx_error", "Which result reports the greatest distance after GeomConvert_ApproxSurface approximation?", "Approximation result and greatest-distance API statement.", "occt_geomconvert_approx_surface"),
    ("fitting", "plate_constraint_error", "What geometric differences can be evaluated on plate surface constraints after construction?", "Distance, angle between normals and curvature evaluation on constraints.", "occt_geomplate_build_plate_surface"),
    ("boundary_continuity", "trim_u_interval", "How can a BRepAdaptor_Surface be restricted to a U interval?", "UTrim contract and resulting trimmed surface.", "occt_brepadaptor_surface"),
    ("boundary_continuity", "trim_v_interval", "How can a BRepAdaptor_Surface be restricted to a V interval?", "VTrim contract and resulting trimmed surface.", "occt_brepadaptor_surface"),
    ("boundary_continuity", "wire_reorder", "Which ShapeFix_Wire operation reorders edges during repair?", "FixReorder API or Perform order showing reordering.", "occt_shapefix_wire"),
    ("boundary_continuity", "wire_closure", "Which grouped fixes does ShapeFix_Wire apply to close a wire?", "FixClosed operation and its connected, degenerated and lacking fixes.", "occt_shapefix_wire"),
    ("boundary_continuity", "seam_pcurves", "How many pcurves should a seam edge have, and how is their order handled?", "Seam edge description with forward and reversed pcurves.", "occt_shapefix_wire"),
    ("boundary_continuity", "face_natural_boundary", "When can ShapeFix_Face add a missing natural boundary?", "FixAddNaturalBound cases and return meaning.", "occt_shapefix_face"),
    ("tolerance_validity", "missing_edge_pcurve", "Which ShapeFix_Edge procedure adds a missing pcurve by projection?", "FixAddPCurve purpose, prerequisites and return status.", "occt_shapefix_edge"),
    ("tolerance_validity", "missing_edge_curve3d", "Which ShapeFix_Edge procedure rebuilds a missing 3D edge curve?", "FixAddCurve3d purpose and success/failure statuses.", "occt_shapefix_edge"),
    ("tolerance_validity", "surface_singularity_precision", "How does ShapeAnalysis_Surface decide whether a surface singularity counts at a given precision?", "HasSingularities definition with singularity size threshold.", "occt_shapeanalysis_surface"),
    ("tolerance_validity", "wire_gap_2d", "What can ShapeFix_Wire do when adjacent edges are connected in 3D but disconnected in 2D?", "FixLacking behavior: vertex tolerance increase or added 2D edge.", "occt_shapefix_wire"),
    ("tolerance_validity", "small_wire_removal", "How is a small-area wire handled during ShapeFix_Face Perform?", "Face fix status or small-area wire handling contract.", "occt_shapefix_face"),
    ("tolerance_validity", "pcurve_self_intersection", "What repair choices are documented for a self-intersecting edge pcurve?", "ShapeFix_Wire repair alternatives and tolerance/geometry conditions.", "occt_shapefix_wire"),
]


def main() -> None:
    dev = [json.loads(line) for line in (ROOT / "data/evaluation/dev_questions.jsonl").read_text(encoding="utf-8").splitlines()]
    dev_families = {row["family_id"] for row in dev}
    sources = {json.loads(line)["source_id"] for line in (ROOT / "data/sources/registry.jsonl").read_text(encoding="utf-8").splitlines()}
    families = [f"test_{item[1]}" for item in QUESTIONS]
    if len(QUESTIONS) != 30 or len(set(families)) != 30 or set(families) & dev_families:
        raise ValueError("Test count or family isolation failed")
    categories = {category: sum(item[0] == category for item in QUESTIONS) for category in {item[0] for item in QUESTIONS}}
    if len(categories) != 5 or set(categories.values()) != {6}:
        raise ValueError(f"Category balance failed: {categories}")
    rows = []
    for i, (category, family, question, need, source) in enumerate(QUESTIONS, 1):
        if source not in sources:
            raise ValueError(f"Unknown independent evidence source: {source}")
        rows.append({"query_id": f"test_en_{i:03d}", "family_id": f"test_{family}", "language": "en",
                     "category": category, "question": question, "evidence_need": need,
                     "independent_evidence_source_id": source, "origin": "synthetic",
                     "source_note": "Assistant-designed from the pinned OCCT source before viewing test rankings; scenario and evidence need require student review.",
                     "review_status": "pending_human_review"})
    target = ROOT / "data/evaluation/test_questions_draft.jsonl"
    target.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    print(f"Wrote {len(rows)} draft questions; categories={categories}")


if __name__ == "__main__":
    main()
