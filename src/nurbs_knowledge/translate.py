"""Offline, pinned Russian-to-English Marian translation."""
from __future__ import annotations

import json
import time
from pathlib import Path

from nurbs_knowledge.common import sha256_file


class RussianEnglishTranslator:
    def __init__(self, root: Path):
        try:
            import torch
            import transformers
            from transformers import MarianMTModel, MarianTokenizer
        except ImportError as exc:
            raise RuntimeError("Install requirements-translation.txt before translation") from exc
        self.root = root
        self.config = json.loads((root / "configs/translation.json").read_text(encoding="utf-8"))
        self.manifest_path = root / "references/literature/verification/translation_model_manifest.json"
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        if (self.config["model_id"], self.config["revision"], self.config["license"]) != (
                manifest.get("model_id"), manifest.get("revision"), manifest.get("license")):
            raise ValueError("Translation model configuration and manifest differ")
        if self.config["device"] != "cpu" or self.config["max_input_tokens"] != 512:
            raise ValueError("Unsupported translation runtime configuration")
        self.model_dir = root / "models/opus-mt-ru-en"
        for name, details in manifest["files"].items():
            path = self.model_dir / name
            if not path.is_file() or sha256_file(path) != details["sha256"]:
                raise ValueError(f"Translation model file hash mismatch: {name}")
        self.torch = torch
        self.transformers_version = transformers.__version__
        self.torch_version = torch.__version__
        self.tokenizer = MarianTokenizer.from_pretrained(self.model_dir, local_files_only=True)
        self.model = MarianMTModel.from_pretrained(self.model_dir, local_files_only=True, use_safetensors=False)
        self.model.eval()
        torch.set_num_threads(min(torch.get_num_threads(), 4))

    def translate(self, query: str) -> dict:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Russian query must not be empty")
        start = time.perf_counter()
        encoded = self.tokenizer(query, return_tensors="pt", truncation=False)
        length = int(encoded["attention_mask"].sum())
        if length > self.config["max_input_tokens"]:
            raise ValueError(f"Translation input has {length} tokens; limit is {self.config['max_input_tokens']}")
        with self.torch.inference_mode():
            output = self.model.generate(**encoded, num_beams=self.config["num_beams"],
                                         max_new_tokens=self.config["max_new_tokens"], do_sample=False)
        output_tokens = int(output.shape[1])
        if output_tokens >= self.config["max_new_tokens"]:
            raise ValueError("Translation reached generation token limit; review query length")
        translated = self.tokenizer.batch_decode(output, skip_special_tokens=True)[0].strip()
        if not translated:
            raise RuntimeError("Translation model returned empty text")
        return {"source_language": "ru", "target_language": "en", "original_query": query,
                "translated_query": translated, "source_token_count": length,
                "output_token_count": output_tokens,
                "translation_seconds": time.perf_counter() - start,
                "model_id": self.config["model_id"], "model_revision": self.config["revision"],
                "config": self.config, "config_sha256": sha256_file(self.root / "configs/translation.json"),
                "model_manifest_sha256": sha256_file(self.manifest_path),
                "torch_version": self.torch_version, "transformers_version": self.transformers_version}
