"""
Complete PDF Processing Pipeline
Processes all PDFs and creates production-ready dataset
"""

import os
import json
import logging
from pathlib import Path
from tqdm import tqdm
import re

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: Path) -> str:
    """
    Extract text from PDF using PyPDF2
    """
    try:
        import PyPDF2

        text = ""
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"

        return text.strip()

    except Exception as e:
        logger.error(f"Error extracting {pdf_path}: {e}")
        return ""


def clean_text(text: str) -> str:
    """Clean extracted text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\.,;:()\-\?!]', '', text)
    return text.strip()


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list:
    """Split text into chunks"""
    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size - overlap):
        chunk = ' '.join(words[i:i + chunk_size])
        if chunk:
            chunks.append(chunk)

    return chunks


def extract_metadata_from_path(pdf_path: Path) -> dict:
    """Extract metadata from file path"""

    parts = str(pdf_path).lower()
    metadata = {
        'source_file': pdf_path.name,
        'year': None,
        'semester': None,
        'course': None,
        'type': 'unknown',
        'marks': None
    }

    # Extract year
    if 'year1' in parts:
        metadata['year'] = 2024  # Adjust to actual year
    elif 'year2' in parts:
        metadata['year'] = 2023
    elif 'year3' in parts:
        metadata['year'] = 2022
    elif 'year4' in parts:
        metadata['year'] = 2021

    # Extract semester
    if 'semester1' in parts:
        metadata['semester'] = 'Semester 1'
    elif 'semester2' in parts:
        metadata['semester'] = 'Semester 2'

    # Extract type
    if 'pyq' in parts or 'question' in parts:
        metadata['type'] = 'pyq'
        metadata['marks'] = 15  # Default
    elif 'note' in parts:
        metadata['type'] = 'theory'

    # Extract course from filename
    filename = pdf_path.stem
    # Remove common patterns
    course = re.sub(r'(pyq|question|paper|exam|\d{4})', '', filename, flags=re.IGNORECASE)
    course = course.replace('_', ' ').replace('-', ' ').strip()
    metadata['course'] = course if course else 'Unknown'

    return metadata


def detect_topic_and_unit(text: str) -> tuple:
    """Detect topic and unit from text"""

    # Common unit patterns
    unit_match = re.search(r'unit[:\s]*(\d+)', text.lower())
    unit = f"Unit {unit_match.group(1)}" if unit_match else "Unit 1"

    # Extract topic (first meaningful sentence or heading)
    lines = text.split('\n')
    topic = "General Topic"

    for line in lines[:20]:  # Check first 20 lines
        line = line.strip()
        if len(line) > 10 and len(line) < 100:
            # Likely a topic/question
            if any(word in line.lower() for word in ['explain', 'describe', 'what', 'define', 'discuss']):
                topic = line[:80]  # First 80 chars
                break

    return topic, unit


def process_all_pdfs():
    """Main processing function"""

    logger.info("🚀 Starting PDF Processing Pipeline...")

    base_dir = Path("data/raw_pdfs")

    if not base_dir.exists():
        logger.error(f"❌ Directory not found: {base_dir}")
        logger.info("Please create the folder structure and add your PDFs")
        return

    # Find all PDFs
    pdf_files = list(base_dir.rglob("*.pdf"))

    if not pdf_files:
        logger.error("❌ No PDF files found!")
        logger.info(f"Please add PDF files to: {base_dir}")
        return

    logger.info(f"📚 Found {len(pdf_files)} PDF files")

    all_data = []
    chunk_id = 1

    # Process each PDF
    for pdf_path in tqdm(pdf_files, desc="Processing PDFs"):
        try:
            # Extract text
            logger.info(f"\nProcessing: {pdf_path.name}")
            text = extract_text_from_pdf(pdf_path)

            if not text or len(text) < 50:
                logger.warning(f"⚠️ Insufficient text extracted from {pdf_path.name}")
                continue

            # Clean text
            text = clean_text(text)

            # Get metadata
            metadata = extract_metadata_from_path(pdf_path)

            # Detect topic and unit
            topic, unit = detect_topic_and_unit(text)
            metadata['topic'] = topic
            metadata['unit'] = unit

            # Chunk text
            chunks = chunk_text(text)

            logger.info(f"  ✓ Extracted {len(chunks)} chunks")

            # Create entries
            for i, chunk in enumerate(chunks):
                entry = {
                    'id': f"chunk_{chunk_id:05d}",
                    'text': chunk,
                    'course': metadata['course'],
                    'unit': metadata['unit'],
                    'topic': metadata['topic'],
                    'type': metadata['type'],
                    'marks': metadata.get('marks', 8),
                    'year': metadata.get('year', 2024),
                    'semester': metadata.get('semester', 'Unknown'),
                    'source_file': metadata['source_file'],
                    'chunk_index': i,
                    'total_chunks': len(chunks)
                }

                all_data.append(entry)
                chunk_id += 1

        except Exception as e:
            logger.error(f"❌ Error processing {pdf_path.name}: {e}")
            continue

    # Save dataset
    output_dir = Path("data/dataset")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "final_dataset.jsonl"

    logger.info(f"\n💾 Saving dataset to: {output_file}")

    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in all_data:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')

    # Summary
    logger.info(f"\n✅ Processing Complete!")
    logger.info(f"📊 Statistics:")
    logger.info(f"   - Total PDFs processed: {len(pdf_files)}")
    logger.info(f"   - Total chunks created: {len(all_data)}")
    logger.info(f"   - Output file: {output_file}")

    # Show breakdown
    courses = {}
    types = {}
    for entry in all_data:
        courses[entry['course']] = courses.get(entry['course'], 0) + 1
        types[entry['type']] = types.get(entry['type'], 0) + 1

    logger.info(f"\n📚 Course Distribution:")
    for course, count in sorted(courses.items(), key=lambda x: x[1], reverse=True)[:10]:
        logger.info(f"   - {course}: {count} chunks")

    logger.info(f"\n📝 Type Distribution:")
    for typ, count in types.items():
        logger.info(f"   - {typ}: {count} chunks")

    logger.info(f"\n🎯 Next Steps:")
    logger.info(f"   1. Review the generated dataset: {output_file}")
    logger.info(f"   2. Initialize ChromaDB: python -m src.vector_db.chroma_client")
    logger.info(f"   3. Restart backend: uvicorn src.backend_api.main:app --port 8001 --reload")

    return all_data


if __name__ == "__main__":
    # Install required package if needed
    try:
        import PyPDF2
    except ImportError:
        logger.info("📦 Installing PyPDF2...")
        os.system("pip install PyPDF2")
        import PyPDF2

    process_all_pdfs()
