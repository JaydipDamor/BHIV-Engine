# backend/ingest.py
# Loads BHIV domain documents into ChromaDB.
# Run once before starting the system: python backend/ingest.py

import os
import sys
import hashlib

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import chromadb
from chromadb.utils import embedding_functions
from config import (
    CHROMA_DB_PATH, COLLECTION_NAME, EMBEDDING_MODEL,
    CHUNK_SIZE, CHUNK_OVERLAP, DATA_DIR
)


def chunk_text(text: str, source: str) -> list[dict]:
    chunks = []
    start = 0
    idx = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        body = text[start:end].strip()
        if body:
            cid = hashlib.md5(f"{source}_{idx}".encode()).hexdigest()
            chunks.append({
                "id": cid,
                "text": body,
                "source": source,
                "chunk_index": idx,
            })
            idx += 1
        start = end - CHUNK_OVERLAP
    return chunks


def load_documents(data_dir: str) -> list[dict]:
    all_chunks = []
    files = [f for f in os.listdir(data_dir) if f.endswith(".md")]
    for filename in sorted(files):
        path = os.path.join(data_dir, filename)
        text = open(path, encoding="utf-8").read()
        chunks = chunk_text(text, source=filename)
        all_chunks.extend(chunks)
        print(f"  {filename} → {len(chunks)} chunks")
    return all_chunks


def ingest():
    print("\n── BHIV Engine: Document Ingestion ────────────────")
    print(f"  Embedding model : {EMBEDDING_MODEL}")
    print(f"  ChromaDB path   : {CHROMA_DB_PATH}")
    print(f"  Data directory  : {DATA_DIR}")
    print(f"  Chunk size      : {CHUNK_SIZE} (overlap: {CHUNK_OVERLAP})")
    print("─────────────────────────────────────────────────────\n")

    print("Loading documents...")
    chunks = load_documents(DATA_DIR)
    print(f"\nTotal chunks: {len(chunks)}\n")

    print("Setting up ChromaDB...")
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBEDDING_MODEL)

    try:
        client.delete_collection(COLLECTION_NAME)
        print(f"  Cleared existing collection: {COLLECTION_NAME}")
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"},
    )

    print("Ingesting chunks...")
    batch_size = 50
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        collection.add(
            ids=[c["id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[{"source": c["source"], "chunk_index": c["chunk_index"]} for c in batch],
        )
        print(f"  Batch {i // batch_size + 1}: {len(batch)} chunks")

    print(f"\n✓ Ingestion complete — {len(chunks)} chunks in '{COLLECTION_NAME}'.\n")


if __name__ == "__main__":
    ingest()
