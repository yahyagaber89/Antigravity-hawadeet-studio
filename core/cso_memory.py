"""CSO Executive Knowledge Base & Vector Memory.

Features:
- Mapped to /knowledge_base/cso_library directory.
- Ingestion pipeline using PyPDF2 and LangChain RecursiveCharacterTextSplitter.
- Local persistent ChromaDB vector store with resilient fallback.
- Enables CSO Agent to query elite MBA/DBA frameworks (Blue Ocean, Behavioral Finance, Kotter, Disney Synergy).
"""

from __future__ import annotations

import logging
import math
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    RecursiveCharacterTextSplitter = None

try:
    import chromadb
    from chromadb.config import Settings
except ImportError:
    chromadb = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("studio.core.cso_memory")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LIBRARY_DIR = REPO_ROOT / "knowledge_base" / "cso_library"
DEFAULT_CHROMA_DIR = REPO_ROOT / ".specify" / "memory" / "chromadb_cso"


class CSOLibraryVectorStore:
    """Enterprise Vector Database for CSO Strategic Frameworks & Academic Literature."""

    def __init__(
        self,
        library_dir: Optional[Path] = None,
        persist_dir: Optional[Path] = None,
    ):
        self.library_dir = Path(library_dir or DEFAULT_LIBRARY_DIR)
        self.library_dir.mkdir(parents=True, exist_ok=True)

        self.persist_dir = Path(persist_dir or DEFAULT_CHROMA_DIR)
        self.persist_dir.mkdir(parents=True, exist_ok=True)

        self.chroma_client = None
        self.collection = None
        self.fallback_docs: List[Dict[str, Any]] = []

        self._init_chromadb()
        self.ingest_library()

    def _init_chromadb(self) -> None:
        """Initialize ChromaDB local persistent client."""
        if chromadb is not None:
            try:
                self.chroma_client = chromadb.PersistentClient(path=str(self.persist_dir))
                self.collection = self.chroma_client.get_or_create_collection(
                    name="cso_strategic_library",
                    metadata={"description": "MBA/DBA Academic Literature and McKinsey/BCG Frameworks"},
                )
                logger.info("ChromaDB initialized successfully at %s", self.persist_dir)
            except Exception as e:
                logger.warning("ChromaDB init failed (%s), using lightweight in-memory fallback", e)
                self.chroma_client = None
                self.collection = None
        else:
            logger.info("ChromaDB not available, using lightweight vector store")

    def _extract_text_from_file(self, file_path: Path) -> str:
        """Extract text from PDF, Markdown, or Text file."""
        ext = file_path.suffix.lower()
        if ext == ".pdf":
            if PyPDF2 is None:
                logger.warning("PyPDF2 not installed, skipping PDF %s", file_path.name)
                return ""
            try:
                text_parts = []
                with open(file_path, "rb") as f:
                    reader = PyPDF2.PdfReader(f)
                    for page in reader.pages:
                        extracted = page.extract_text()
                        if extracted:
                            text_parts.append(extracted)
                return "\n".join(text_parts)
            except Exception as e:
                logger.error("Error reading PDF %s: %s", file_path.name, e)
                return ""
        else:
            try:
                return file_path.read_text(encoding="utf-8", errors="ignore")
            except Exception as e:
                logger.error("Error reading text file %s: %s", file_path.name, e)
                return ""

    def _chunk_text(self, text: str, source_name: str) -> List[Dict[str, Any]]:
        """Chunk document text using LangChain recursive splitter."""
        if not text.strip():
            return []

        if RecursiveCharacterTextSplitter is not None:
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=900,
                chunk_overlap=120,
                separators=["\n## ", "\n### ", "\n\n", "\n", ". ", " "],
            )
            chunks = splitter.split_text(text)
        else:
            # Simple paragraph splitter fallback
            paragraphs = text.split("\n\n")
            chunks = [p.strip() for p in paragraphs if len(p.strip()) > 50]

        chunk_docs = []
        for i, chunk in enumerate(chunks):
            chunk_docs.append({
                "id": f"{source_name}_chunk_{i}",
                "text": chunk,
                "metadata": {"source": source_name, "chunk_index": i},
            })
        return chunk_docs

    def ingest_library(self, force: bool = False) -> int:
        """Ingest and vectorize all documents in the CSO library directory.
        
        Only ingests new or un-ingested files unless force=True.
        """
        if not self.library_dir.exists():
            return 0

        files = [p for p in self.library_dir.iterdir() if p.is_file() and p.suffix.lower() in [".md", ".pdf", ".txt"]]
        
        already_ingested = set()
        if not force and self.collection is not None:
            try:
                # Check which source files are already in ChromaDB
                existing = self.collection.get(include=["metadatas"])
                if existing and "metadatas" in existing and existing["metadatas"]:
                    for m in existing["metadatas"]:
                        if m and "source" in m:
                            already_ingested.add(m["source"])
            except Exception as e:
                logger.debug("Could not inspect existing collection sources: %s", e)

        total_chunks = 0
        new_files_count = 0

        for file_path in files:
            if not force and file_path.name in already_ingested:
                continue

            text = self._extract_text_from_file(file_path)
            if not text:
                continue

            chunks = self._chunk_text(text, file_path.name)
            if not chunks:
                continue

            # Ingest to ChromaDB
            if self.collection is not None:
                try:
                    ids = [c["id"] for c in chunks]
                    documents = [c["text"] for c in chunks]
                    metadatas = [c["metadata"] for c in chunks]
                    self.collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
                except Exception as e:
                    logger.warning("Error upserting to ChromaDB: %s", e)

            # Keep in fallback store for resilient scoring
            for c in chunks:
                self.fallback_docs.append(c)

            total_chunks += len(chunks)
            new_files_count += 1

        if new_files_count > 0:
            logger.info("Ingested %d new files (%d chunks) into CSO vector library.", new_files_count, total_chunks)
        else:
            logger.info("CSO vector library already up-to-date (%d files, %d chunks).", len(files), self.collection.count() if self.collection else 0)
        return total_chunks

    def _tokenize(self, text: str) -> List[str]:
        clean = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text.lower())
        return [t.strip() for t in clean.split() if len(t.strip()) > 1]

    def _compute_l2_vector(self, text: str) -> Dict[str, float]:
        tokens = self._tokenize(text)
        if not tokens:
            return {}
        counts: Dict[str, float] = {}
        for t in tokens:
            counts[t] = counts.get(t, 0.0) + 1.0
        norm = math.sqrt(sum(v * v for v in counts.values())) or 1.0
        return {k: v / norm for k, v in counts.items()}

    def _cosine(self, v1: Dict[str, float], v2: Dict[str, float]) -> float:
        if not v1 or not v2:
            return 0.0
        common = set(v1.keys()) & set(v2.keys())
        return sum(v1[k] * v2[k] for k in common)

    def query_frameworks(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Query vector database for relevant frameworks (Blue Ocean, Behavioral Finance, Kotter, etc.)."""
        # Try ChromaDB query first
        if self.collection is not None:
            try:
                count = self.collection.count()
                if count > 0:
                    results = self.collection.query(
                        query_texts=[query],
                        n_results=min(top_k, count),
                    )
                    docs = results.get("documents", [[]])[0]
                    metadatas = results.get("metadatas", [[]])[0]
                    distances = results.get("distances", [[]])[0] if "distances" in results else [0.1] * len(docs)

                    formatted = []
                    for i, doc in enumerate(docs):
                        formatted.append({
                            "framework_content": doc,
                            "source": metadatas[i].get("source", "cso_library") if i < len(metadatas) else "cso_library",
                            "relevance_score": round(1.0 - (distances[i] if i < len(distances) and distances[i] is not None else 0.1), 4),
                        })
                    if formatted:
                        return formatted
            except Exception as e:
                logger.warning("ChromaDB query failed (%s), falling back to local cosine scoring", e)

        # Fallback to local cosine scoring
        q_vec = self._compute_l2_vector(query)
        scored = []
        for doc in self.fallback_docs:
            d_vec = self._compute_l2_vector(doc["text"])
            score = self._cosine(q_vec, d_vec)
            if score > 0.05 or not q_vec:
                scored.append((score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "framework_content": doc["text"],
                "source": doc["metadata"].get("source", "cso_library"),
                "relevance_score": round(score, 4),
            }
            for score, doc in scored[:top_k]
        ]

