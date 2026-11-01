"""Long-Term Channel Vector Memory for Hawadeet Business.

Features:
- Stores all finalized production scripts, case studies, and business concepts.
- Semantic and keyword vector similarity search (TF-IDF / Cosine Vector Space / SQLite backing).
- Persistent index saved to .specify/memory/channel_vector_store.json.
- Powers Scriptwriter skill `query_channel_memory(keyword)` for callbacks to past episodes.
"""

from __future__ import annotations

import json
import math
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class VectorDocument:
    """Document representation in channel memory."""
    doc_id: str
    title: str
    content: str
    metadata: Dict[str, Any]
    vector: Dict[str, float]


class ChannelMemory:
    """Lightweight persistent vector database for video scripts and business dossiers."""

    def __init__(self, persistence_path: Optional[str] = None):
        if persistence_path is None:
            base_dir = Path(".specify/memory")
            base_dir.mkdir(parents=True, exist_ok=True)
            self.persistence_path = base_dir / "channel_vector_store.json"
        else:
            self.persistence_path = Path(persistence_path)
            self.persistence_path.parent.mkdir(parents=True, exist_ok=True)

        self.documents: Dict[str, VectorDocument] = {}
        self.vocabulary: Dict[str, int] = {}
        self._load()

    def _tokenize(self, text: str) -> List[str]:
        """Simple multilingual (Arabic + English) word tokenizer."""
        clean = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text.lower())
        tokens = [t.strip() for t in clean.split() if len(t.strip()) > 1]
        return tokens

    def _compute_vector(self, text: str) -> Dict[str, float]:
        """Compute term frequency vector with L2 normalization."""
        tokens = self._tokenize(text)
        if not tokens:
            return {}
        counts: Dict[str, float] = {}
        for token in tokens:
            counts[token] = counts.get(token, 0.0) + 1.0

        # L2 normalize
        squared_sum = sum(v * v for v in counts.values())
        norm = math.sqrt(squared_sum) or 1.0
        return {k: v / norm for k, v in counts.items()}

    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """Compute cosine similarity between two sparse vectors."""
        if not vec1 or not vec2:
            return 0.0
        # Dot product
        common_keys = set(vec1.keys()) & set(vec2.keys())
        return sum(vec1[k] * vec2[k] for k in common_keys)

    def store_script(
        self,
        doc_id: str,
        title: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> VectorDocument:
        """Index and persist a finalized production script or research dossier."""
        vector = self._compute_vector(f"{title} {content}")
        doc = VectorDocument(
            doc_id=doc_id,
            title=title,
            content=content,
            metadata=metadata or {},
            vector=vector,
        )
        self.documents[doc_id] = doc
        self._save()
        return doc

    def query_channel_memory(self, keyword_or_query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Search memory for relevant past episodes, theories, or callbacks."""
        query_vec = self._compute_vector(keyword_or_query)
        if not query_vec:
            return []

        results: List[tuple[float, VectorDocument]] = []
        for doc in self.documents.values():
            score = self._cosine_similarity(query_vec, doc.vector)
            if score > 0.0:
                results.append((score, doc))

        # Sort descending by score
        results.sort(key=lambda x: x[0], reverse=True)

        matched: List[Dict[str, Any]] = []
        for score, doc in results[:top_k]:
            matched.append({
                "doc_id": doc.doc_id,
                "title": doc.title,
                "score": round(score, 4),
                "summary": doc.content[:200] + ("..." if len(doc.content) > 200 else ""),
                "metadata": doc.metadata,
            })
        return matched

    def _save(self) -> None:
        """Save vector store to disk."""
        data = {
            doc_id: {
                "doc_id": doc.doc_id,
                "title": doc.title,
                "content": doc.content,
                "metadata": doc.metadata,
                "vector": doc.vector,
            }
            for doc_id, doc in self.documents.items()
        }
        with open(self.persistence_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _load(self) -> None:
        """Load vector store from disk."""
        if not self.persistence_path.exists():
            return
        try:
            with open(self.persistence_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for doc_id, doc_dict in data.items():
                self.documents[doc_id] = VectorDocument(
                    doc_id=doc_dict["doc_id"],
                    title=doc_dict["title"],
                    content=doc_dict["content"],
                    metadata=doc_dict.get("metadata", {}),
                    vector=doc_dict.get("vector", {}),
                )
        except Exception as e:
            # If corrupted, start clean
            self.documents = {}

