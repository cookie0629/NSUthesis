"""Download the user-specified, revision-pinned Marian model for local use."""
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

    config = json.loads((ROOT / "configs/translation.json").read_text(encoding="utf-8"))
    model_dir = ROOT / "models/opus-mt-ru-en"
    files = ["README.md", "config.json", "generation_config.json", "pytorch_model.bin",
             "source.spm", "target.spm", "vocab.json", "tokenizer_config.json"]
    snapshot_download(repo_id=config["model_id"], revision=config["revision"], local_dir=model_dir,
                      allow_patterns=files)
    info = HfApi().model_info(config["model_id"], revision=config["revision"])
    if info.sha != config["revision"] or info.card_data.license != config["license"]:
        raise ValueError("Translation model revision or license mismatch")
    missing = [name for name in files if not (model_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing translation files: {missing}")
    manifest = {"model_id": config["model_id"], "revision": info.sha, "license": info.card_data.license,
                "downloaded_at": datetime.now(timezone.utc).isoformat(),
                "model_card_url": f"https://huggingface.co/{config['model_id']}/blob/{info.sha}/README.md",
                "files": {name: {"bytes": (model_dir / name).stat().st_size,
                                 "sha256": sha256_file(model_dir / name)} for name in files}}
    target = ROOT / "references/literature/verification/translation_model_manifest.json"
    target.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "references/literature/verification/translation_model_card.md").write_bytes((model_dir / "README.md").read_bytes())
    print(json.dumps({"revision": info.sha, "files": len(files), "bytes": sum(item["bytes"] for item in manifest["files"].values())}))


if __name__ == "__main__":
    main()
