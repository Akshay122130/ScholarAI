"""
Rebuild Vector Database with Full Dataset
"""

import logging
from pathlib import Path
from src.vector_db.chroma_client import ChromaDBClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def rebuild_database():
    """Rebuild ChromaDB with full dataset"""

    logger.info("🗄️ Rebuilding vector database...")

    # Initialize client
    client = ChromaDBClient()

    # Delete existing collection
    try:
        client.delete_collection()
        logger.info("✅ Deleted old collection")
    except:
        pass

    # Recreate and load new data
    client = ChromaDBClient()  # Recreate

    # Load from processed dataset
    dataset_path = Path("data/processed/full_dataset.jsonl")

    if dataset_path.exists():
        client.load_from_dataset(str(dataset_path))
        logger.info("✅ Database rebuilt successfully!")
    else:
        logger.error(f"❌ Dataset not found: {dataset_path}")
        logger.info("Run: python process_full_dataset.py first")

    # Show stats
    stats = client.get_collection_stats()
    logger.info(f"\n📊 Database Statistics:")
    logger.info(f"   Documents: {stats['count']}")
    logger.info(f"   Collection: {stats['name']}")


if __name__ == "__main__":
    rebuild_database()
