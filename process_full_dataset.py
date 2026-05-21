"""
Full Dataset Processing Pipeline
Processes all PDFs from 1st to 4th year
"""

import os
import logging
from pathlib import Path
from tqdm import tqdm
import json

from src.pdf_extraction.pdf_to_text import PDFExtractor
from src.chunking.chunker import TextChunker
from src.metadata_parser.pyq_parser import PYQParser

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def process_all_years():
    """Process all year materials"""

    base_dir = Path("data/raw_pdfs")
    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Initialize processors
    extractor = PDFExtractor()
    chunker = TextChunker()
    parser = PYQParser()

    all_processed_data = []

    # Process each year
    for year in range(1, 5):
        year_dir = base_dir / f"{year}st_year" if year == 1 else base_dir / f"{year}nd_year" if year == 2 else base_dir / f"{year}rd_year" if year == 3 else base_dir / f"{year}th_year"

        if not year_dir.exists():
            logger.warning(f"Directory not found: {year_dir}")
            continue

        logger.info(f"\n📚 Processing Year {year}...")

        # Find all PDFs
        pdf_files = list(year_dir.rglob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files")

        for pdf_path in tqdm(pdf_files, desc=f"Year {year}"):
            try:
                # Extract text
                extracted = extractor.extract_text_from_pdf(pdf_path)

                # Determine document type and metadata
                doc_metadata = extract_metadata_from_path(pdf_path)

                # Chunk text
                chunks = chunker.chunk_with_context(
                    extracted.get('text', ''),
                    metadata=doc_metadata
                )

                # Parse metadata
                for chunk in chunks:
                    parsed = parser.parse_chunk(chunk)
                    all_processed_data.append(parsed)

            except Exception as e:
                logger.error(f"Error processing {pdf_path}: {e}")
                continue

    # Save final dataset
    output_file = output_dir / "full_dataset.jsonl"
    with open(output_file, 'w', encoding='utf-8') as f:
        for item in all_processed_data:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')

    logger.info(f"\n✅ Processing complete!")
    logger.info(f"📊 Total entries: {len(all_processed_data)}")
    logger.info(f"📁 Saved to: {output_file}")

    return all_processed_data


def extract_metadata_from_path(pdf_path: Path) -> dict:
    """Extract metadata from file path and name"""

    parts = pdf_path.parts
    metadata = {
        'source_file': pdf_path.name,
        'year': None,
        'semester': None,
        'course': None,
        'type': 'unknown'
    }

    # Extract year
    for part in parts:
        if 'year' in part.lower():
            if '1st' in part or '1' in part:
                metadata['year'] = 1
            elif '2nd' in part or '2' in part:
                metadata['year'] = 2
            elif '3rd' in part or '3' in part:
                metadata['year'] = 3
            elif '4th' in part or '4' in part:
                metadata['year'] = 4

    # Extract semester
    for part in parts:
        if 'sem' in part.lower():
            if '1' in part:
                metadata['semester'] = 1
            elif '2' in part:
                metadata['semester'] = 2

    # Extract type
    for part in parts:
        if 'pyq' in part.lower() or 'question' in part.lower():
            metadata['type'] = 'pyq'
        elif 'note' in part.lower():
            metadata['type'] = 'theory'
        elif 'syllabus' in part.lower():
            metadata['type'] = 'syllabus'

    # Extract course from filename
    filename = pdf_path.stem
    # Simple course extraction (you can enhance this)
    metadata['course'] = filename.split('_')[0] if '_' in filename else filename

    return metadata


if __name__ == "__main__":
    process_all_years()
