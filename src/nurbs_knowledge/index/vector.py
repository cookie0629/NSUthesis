"""Revision-pinned E5 embeddings with local ONNX CPU inference and corpus cache."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

from nurbs_knowledge.common import sha256_file


class VectorIndex:
    def __init__(self, root: Path, chunks: list[dict], config: dict):
        try:
            import numpy as np
            import onnxruntime as ort
            from tokenizers import Tokenizer
        except ImportError as exc:
            raise RuntimeError("Install requirements-vector.txt before using V or H") from exc
        self.np = np
        self.root = root
        self.chunks = sorted(chunks, key=lambda item: item["chunk_id"])
        self.config = config
        self.model_dir = root / "models/e5-small"
        self.model_path = self.model_dir / config["onnx_file"]
        self.tokenizer_path = self.model_dir / config["tokenizer_file"]
        manifest_path = root / "references/literature/verification/e5_model_manifest.json"
        if not manifest_path.is_file():
            raise RuntimeError("Model manifest missing; run scripts/download_model.py")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("revision") != config["revision"] or manifest.get("license") != "mit":
            raise ValueError("Model revision/license mismatch")
        for path in (self.model_path, self.tokenizer_path):
            relative = path.relative_to(self.model_dir).as_posix()
            if relative not in manifest["files"] or sha256_file(path) != manifest["files"][relative]["sha256"]:
                raise ValueError(f"Model file hash mismatch: {relative}")
        self.tokenizer = Tokenizer.from_file(str(self.tokenizer_path))
        self.session = ort.InferenceSession(str(self.model_path), providers=["CPUExecutionProvider"])
        self.input_names = {item.name for item in self.session.get_inputs()}
        if not {"input_ids", "attention_mask"} <= self.input_names:
            raise ValueError(f"Unsupported ONNX inputs: {sorted(self.input_names)}")
        self.ids = [chunk["chunk_id"] for chunk in self.chunks]
        self.cache_path = self._cache_path()
        self.matrix = self._load_cache()

    def _cache_path(self) -> Path:
        payload = json.dumps({"ids": self.ids, "hashes": [x["content_sha256"] for x in self.chunks],
                              "model": self.config["revision"], "config": self.config}, sort_keys=True).encode("utf-8")
        digest = hashlib.sha256(payload).hexdigest()
        return self.root / "data/indexes/e5-small" / f"{digest}.npz"

    def _load_cache(self):
        if not self.cache_path.exists():
            return None
        with self.np.load(self.cache_path, allow_pickle=False) as data:
            ids = data["ids"].tolist()
            vectors = data["vectors"]
        if ids != self.ids or vectors.shape[0] != len(self.ids) or not self.np.isfinite(vectors).all():
            raise ValueError("Vector cache content is inconsistent")
        return vectors

    def token_count(self, text: str, prefix: str) -> int:
        return len(self.tokenizer.encode(prefix + text).ids)

    def _embed(self, text: str, prefix: str):
        ids = self.tokenizer.encode(prefix + text).ids
        if len(ids) > self.config["max_tokens"]:
            raise ValueError(f"E5 input has {len(ids)} tokens, limit is {self.config['max_tokens']}; split source before indexing")
        if not ids:
            raise ValueError("Empty E5 input")
        token_ids = self.np.asarray([ids], dtype=self.np.int64)
        mask = self.np.ones_like(token_ids)
        feeds = {"input_ids": token_ids, "attention_mask": mask}
        if "token_type_ids" in self.input_names:
            feeds["token_type_ids"] = self.np.zeros_like(token_ids)
        hidden = self.session.run(None, feeds)[0]
        vector = (hidden * mask[..., None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
        vector = vector[0].astype(self.np.float32)
        norm = float(self.np.linalg.norm(vector))
        if not math.isfinite(norm) or norm == 0:
            raise ValueError("Invalid vector norm")
        return vector / norm

    def prepare(self) -> Path:
        if self.matrix is None:
            rows = []
            for chunk in self.chunks:
                try:
                    rows.append(self._embed(chunk["text"], self.config["passage_prefix"]))
                except ValueError as exc:
                    raise ValueError(f"{chunk['chunk_id']}: {exc}") from exc
            self.matrix = self.np.stack(rows) if rows else self.np.empty((0, 0), dtype=self.np.float32)
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            with self.cache_path.open("wb") as output:
                self.np.savez_compressed(output, ids=self.np.asarray(self.ids), vectors=self.matrix)
        return self.cache_path

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        if not query.strip():
            raise ValueError("query must not be empty")
        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
            raise ValueError("top_k must be a positive integer")
        if self.matrix is None:
            raise RuntimeError("Vector cache missing; run prepare-index")
        query_vector = self._embed(query, self.config["query_prefix"])
        scores = self.matrix @ query_vector
        ordered = sorted(range(len(scores)), key=lambda i: (-float(scores[i]), self.ids[i]))[:top_k]
        return [{**self.chunks[i], "score": float(scores[i]), "rank": rank}
                for rank, i in enumerate(ordered, 1)]
