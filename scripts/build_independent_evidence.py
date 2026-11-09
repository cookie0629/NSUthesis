"""Record pre-ranking, source-led evidence lookup for the 30 test questions.

These are candidate evidence locations, not relevance grades. This script reads
only the question and source files, never retrieval output.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHUNK_IDS = [
    "occt_brepadaptor_surface_L0060_L0063",
    "occt_brepbuilderapi_makeface_L0259_L0271",
    "occt_breplib_find_surface_L0028_L0047",
    "occt_geomconvert_approx_surface_L0027_L0029",
    "occt_geomplate_build_plate_surface_L0044_L0052",
    "occt_shapeanalysis_surface_L0033_L0057",
    "occt_geom_surface_L0137_L0139",
    "occt_geom_bspline_surface_L0060_L0095",
    "occt_geom_bspline_surface_L0101_L0142",
    "occt_brepadaptor_surface_L0236_L0239",
    "occt_brepbuilderapi_makeface_L0169_L0172",
    "occt_brep_tool_L0119_L0125",
    "occt_geomconvert_approx_surface_L0035_L0045",
    "occt_geomplate_build_plate_surface_L0089_L0114",
    "occt_geomplate_build_plate_surface_L0089_L0114",
    "occt_breplib_find_surface_L0028_L0047",
    "occt_geomconvert_approx_surface_L0086_L0089",
    "occt_geomplate_build_plate_surface_L0209_L0211",
    "occt_brepadaptor_surface_L0133_L0137",
    "occt_brepadaptor_surface_L0142_L0145",
    "occt_shapefix_wire_L0269_L0270",
    "occt_shapefix_wire_L0317_L0321",
    "occt_shapefix_wire_L0355_L0368",
    "occt_shapefix_face_L0188_L0193",
    "occt_shapefix_edge_L0101_L0117",
    "occt_shapefix_edge_L0125_L0132",
    "occt_shapeanalysis_surface_L0103_L0105",
    "occt_shapefix_wire_L0392_L0397",
    "occt_shapefix_face_L0232_L0243",
    "occt_shapefix_wire_L0517_L0526",
]


def main() -> None:
    questions = [json.loads(line) for line in (ROOT / "data/evaluation/test_questions_draft.jsonl").read_text(encoding="utf-8").splitlines()]
    chunks = {row["chunk_id"]: row for row in (json.loads(line) for line in
              (ROOT / "data/processed/chunks.jsonl").read_text(encoding="utf-8").splitlines())}
    if len(questions) != 30 or len(CHUNK_IDS) != 30:
        raise ValueError("Expected 30 source-led evidence records")
    date = datetime.now(timezone.utc).isoformat()
    records = []
    for q, cid in zip(questions, CHUNK_IDS):
        chunk = chunks[cid]
        if chunk["source_id"] != q["independent_evidence_source_id"]:
            raise ValueError(f"Evidence source differs from preselected question source: {q['query_id']}")
        records.append({"query_id": q["query_id"], "search_status": "found", "chunk_id": cid,
                        "finder": "assistant_pre_run_source_lookup", "found_at": date,
                        "locator": chunk["locator"], "reason": "Source-led candidate for the prewritten evidence need; not a relevance grade."})
    path = ROOT / "data/evaluation/independent_evidence.jsonl"
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records), encoding="utf-8")
    print(f"Wrote {len(records)} pre-ranking evidence candidates to {path}")


if __name__ == "__main__":
    main()
