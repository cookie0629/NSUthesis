"""Archive publisher/Crossref metadata for additional method references."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DOIS = {
    "rrf_2009": ("10.1145/1571941.1572114", "Reciprocal rank fusion"),
    "ndcg_2002": ("10.1145/582415.582418", "Cumulated gain-based evaluation"),
    "query_expansion_2012": ("10.1145/2071389.2071390", "A survey of automatic query expansion"),
    "dpr_2020": ("10.18653/v1/2020.emnlp-main.550", "Dense Passage Retrieval"),
    "nurbs_book": ("10.1007/978-3-642-59223-2", "The NURBS Book"),
    "colbert_2020": ("10.1145/3397271.3401075", "ColBERT"),
    "e5_2024": ("10.48550/arXiv.2402.05672", "Multilingual E5"),
}


def main() -> None:
    directory = ROOT / "references/literature/verification"
    results = []
    for name, (doi, title_fragment) in DOIS.items():
        url = "https://api.crossref.org/works/" + quote(doi, safe="")
        row = {"id": name, "doi": doi, "url": url}
        try:
            req = Request(url, headers={"User-Agent": "NURBS-thesis/0.1 (academic metadata verification)"})
            with urlopen(req, timeout=30) as response:
                payload = response.read()
            message = json.loads(payload)["message"]
            titles = message.get("title") or []
            if not titles or title_fragment.casefold() not in titles[0].casefold():
                raise ValueError(f"Unexpected title: {titles}")
            target = directory / f"{name}_crossref.json"
            target.write_bytes(payload)
            row.update(status="verified_metadata", title=titles[0],
                       authors=[(a.get("given", "") + " " + a.get("family", "")).strip() for a in message.get("author", [])],
                       published=message.get("published", {}).get("date-parts"),
                       container=message.get("container-title"),
                       retrieved_at=datetime.now(timezone.utc).isoformat(),
                       local_path=target.relative_to(ROOT).as_posix(),
                       sha256=hashlib.sha256(payload).hexdigest())
        except Exception as exc:
            row.update(status="pending", reason=str(exc))
        results.append(row)
        print(name, row["status"])
    (directory / "additional_method_verification.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
