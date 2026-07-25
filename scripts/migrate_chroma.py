#!/usr/bin/env python3
"""
Migration script to add `is_enabled=True` to all existing ChromaDB documents.
Run this once to migrate existing data.
"""

import sys
import os

# Add the root of the project to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.db.chroma import get_collection


def migrate():
    collection = get_collection()
    # Fetch all documents to see their metadata
    results = collection.get()

    ids = results.get("ids", [])
    metadatas = results.get("metadatas", [])

    if not ids:
        print("No documents found in the database. Nothing to migrate.")
        return

    print(f"Found {len(ids)} chunks to verify/migrate...")

    update_ids = []
    update_metadatas = []

    for chunk_id, meta in zip(ids, metadatas):
        if meta and "is_enabled" not in meta:
            meta["is_enabled"] = True
            if "file_size" not in meta:
                meta["file_size"] = 0
            update_ids.append(chunk_id)
            update_metadatas.append(meta)

    if update_ids:
        # ChromaDB limits batch sizes, we can update in batches of 4000
        batch_size = 4000
        for i in range(0, len(update_ids), batch_size):
            collection.update(
                ids=update_ids[i : i + batch_size],
                metadatas=update_metadatas[i : i + batch_size],
            )
        print(f"Successfully migrated {len(update_ids)} chunks.")
    else:
        print("All chunks are already migrated.")


if __name__ == "__main__":
    migrate()
