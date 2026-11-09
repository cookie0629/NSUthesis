"""Archive openly accessible method papers without bypassing TLS checks."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PAPERS = {
    "sbert_2019": "https://aclanthology.org/D19-1410.pdf",
    "dpr_2020": "https://aclanthology.org/2020.emnlp-main.550.pdf",
    "rag_2020": "https://proceedings.neurips.cc/paper_files/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf",
}


def main() -> None:
    output = ROOT / "references/literature/fulltext"
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for name, url in PAPERS.items():
        record = {"id": name, "url": url}
        try:
            with urlopen(Request(url, headers={"User-Agent": "NURBS-thesis/0.1"}), timeout=60) as response:
                payload = response.read()
            if not payload.startswith(b"%PDF"):
                raise ValueError("Response is not a PDF")
            path = output / f"{name}.pdf"
            path.write_bytes(payload)
            record.update(status="downloaded", local_path=path.relative_to(ROOT).as_posix(),
                          bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest(),
                          retrieved_at=datetime.now(timezone.utc).isoformat())
        except Exception as exc:
            record.update(status="pending", reason=str(exc))
        records.append(record)
        print(name, record["status"])
    (output / "manifest.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
