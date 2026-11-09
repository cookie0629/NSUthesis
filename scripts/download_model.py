"""Download a revision-pinned local E5 ONNX snapshot and record file hashes."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from nurbs_knowledge.common import sha256_file  # noqa: E402


def main() -> None:
    from huggingface_hub import HfApi, snapshot_download

    config = json.loads((ROOT / "configs/vector.json").read_text(encoding="utf-8"))
    model_dir = ROOT / "models/e5-small"
    snapshot_download(
        repo_id=config["model_id"], revision=config["revision"], local_dir=model_dir,
        allow_patterns=["onnx/model.onnx", "onnx/tokenizer.json", "onnx/config.json",
                        "onnx/tokenizer_config.json", "onnx/special_tokens_map.json", "README.md"],
    )
    files = sorted(path for path in model_dir.rglob("*") if path.is_file() and ".cache" not in path.parts)
    for filename in (config["onnx_file"], config["tokenizer_file"]):
        if not (model_dir / filename).exists():
            raise FileNotFoundError(filename)
    info = HfApi().model_info(config["model_id"], revision=config["revision"])
    if info.sha != config["revision"] or info.card_data.license != "mit":
        raise ValueError("Model revision or license differs from the verified choice")
    manifest = {
        "model_id": config["model_id"], "revision": info.sha, "license": "mit",
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
        "model_card_url": f"https://huggingface.co/{config['model_id']}/blob/{info.sha}/README.md",
        "files": {path.relative_to(model_dir).as_posix(): {"bytes": path.stat().st_size, "sha256": sha256_file(path)} for path in files},
    }
    location = ROOT / "references/literature/verification/e5_model_manifest.json"
    location.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "references/literature/verification/e5_model_card.md").write_bytes((model_dir / "README.md").read_bytes())
    print(json.dumps({"revision": info.sha, "files": len(files), "bytes": sum(path.stat().st_size for path in files)}))


if __name__ == "__main__":
    main()
