"""
Generate synthetic sample dataset for AI-Teacher LLM
Creates a small JSONL file with 10 sample entries for immediate testing
"""

import json
import os
from pathlib import Path
from typing import List, Dict, Any

def create_sample_data() -> List[Dict[str, Any]]:
    """
    Create synthetic sample dataset entries

    Returns:
        List of sample data entries
    """
    samples = [
        {
            "id": "chunk_001",
            "course": "Computer Networks",
            "unit": "Unit 2",
            "topic": "OSI Model",
            "type": "theory",
            "marks": 15,
            "year": 2024,
            "text": "The OSI (Open Systems Interconnection) model is a conceptual framework that standardizes the functions of a telecommunication or computing system into seven abstraction layers. Each layer serves a specific purpose: Physical Layer handles physical connections, Data Link Layer provides node-to-node transfer, Network Layer manages routing, Transport Layer ensures reliable transfer, Session Layer manages sessions, Presentation Layer handles data formatting, and Application Layer provides network services to applications.",
            "diagram": None
        },
        {
            "id": "chunk_002",
            "course": "Computer Networks",
            "unit": "Unit 2",
            "topic": "TCP vs UDP",
            "type": "pyq",
            "marks": 8,
            "year": 2023,
            "text": "Compare TCP and UDP protocols. TCP is connection-oriented and reliable while UDP is connectionless and faster. TCP guarantees delivery with error checking, while UDP does not guarantee delivery but has lower overhead.",
            "diagram": None
        },
        {
            "id": "chunk_003",
            "course": "Operating Systems",
            "unit": "Unit 3",
            "topic": "Process Scheduling Algorithms",
            "type": "theory",
            "marks": 15,
            "year": 2024,
            "text": "Process scheduling algorithms determine CPU allocation. FCFS executes processes in arrival order. SJF selects shortest job first. Round Robin uses time quantum for fair allocation. Priority Scheduling assigns priority values. Each has trade-offs between waiting time, turnaround time, and fairness.",
            "diagram": None
        },
        {
            "id": "chunk_004",
            "course": "Database Management Systems",
            "unit": "Unit 1",
            "topic": "Normalization",
            "type": "pyq",
            "marks": 15,
            "year": 2023,
            "text": "Database normalization organizes data to minimize redundancy. 1NF ensures atomic values. 2NF eliminates partial dependencies. 3NF removes transitive dependencies. BCNF is stricter form of 3NF. Benefits include reduced redundancy and improved data integrity.",
            "diagram": None
        },
        {
            "id": "chunk_005",
            "course": "Data Structures",
            "unit": "Unit 2",
            "topic": "Binary Search Trees",
            "type": "theory",
            "marks": 8,
            "year": 2024,
            "text": "Binary Search Tree is a hierarchical structure where left subtree has smaller values and right subtree has larger values. Operations include search, insertion, and deletion with O(log n) average time complexity in balanced trees. BST provides efficient searching and sorting.",
            "diagram": None
        },
        {
            "id": "chunk_006",
            "course": "Software Engineering",
            "unit": "Unit 1",
            "topic": "SDLC Models",
            "type": "pyq",
            "marks": 15,
            "year": 2023,
            "text": "Software Development Life Cycle models include Waterfall (sequential phases), Iterative (repeated cycles), Spiral (risk-focused), Agile (iterative sprints), and V-Model (testing emphasis). Each model suits different project requirements and constraints.",
            "diagram": None
        },
        {
            "id": "chunk_007",
            "course": "Computer Networks",
            "unit": "Unit 3",
            "topic": "IP Addressing",
            "type": "theory",
            "marks": 8,
            "year": 2024,
            "text": "IP addressing uses 32-bit addresses divided into network and host portions. Classes A, B, C define address ranges. Private IP ranges exist for internal networks. Subnetting divides networks into smaller segments. CIDR notation provides flexible addressing.",
            "diagram": None
        },
        {
            "id": "chunk_008",
            "course": "Operating Systems",
            "unit": "Unit 4",
            "topic": "Deadlock",
            "type": "pyq",
            "marks": 8,
            "year": 2023,
            "text": "Deadlock occurs when processes wait for resources held by others. Four necessary conditions: Mutual Exclusion, Hold and Wait, No Preemption, Circular Wait. Handling strategies include Prevention, Avoidance, Detection and Recovery, or Ignore.",
            "diagram": None
        },
        {
            "id": "chunk_009",
            "course": "Database Management Systems",
            "unit": "Unit 3",
            "topic": "Transaction Management",
            "type": "theory",
            "marks": 15,
            "year": 2024,
            "text": "Transaction management ensures ACID properties: Atomicity (all or nothing), Consistency (valid state transitions), Isolation (concurrent execution), Durability (permanent changes). Concurrency control uses locks and timestamps. Recovery uses logs and checkpoints.",
            "diagram": None
        },
        {
            "id": "chunk_010",
            "course": "Software Engineering",
            "unit": "Unit 2",
            "topic": "Software Testing",
            "type": "pyq",
            "marks": 8,
            "year": 2024,
            "text": "Software testing levels include Unit Testing (individual components), Integration Testing (combined units), System Testing (complete system), and Acceptance Testing (user validation). Testing ensures quality and identifies defects before deployment.",
            "diagram": None
        }
    ]

    return samples


def save_dataset(samples: List[Dict[str, Any]], output_path: Path) -> None:
    """
    Save sample dataset to JSONL file

    Args:
        samples: List of sample data entries
        output_path: Path to output JSONL file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        for sample in samples:
            # Ensure all values are JSON serializable
            clean_sample = {}
            for key, value in sample.items():
                if value is None:
                    clean_sample[key] = None
                elif isinstance(value, (str, int, float, bool)):
                    clean_sample[key] = value
                elif isinstance(value, dict):
                    clean_sample[key] = value
                elif isinstance(value, list):
                    clean_sample[key] = value
                else:
                    clean_sample[key] = str(value)

            json_line = json.dumps(clean_sample, ensure_ascii=False)
            f.write(json_line + '\n')

    print(f"✅ Generated {len(samples)} sample entries")
    print(f"📁 Saved to: {output_path}")


def main():
    """Main execution function"""
    print("🚀 Generating sample dataset for AI-Teacher LLM...\n")

    # Create sample data
    samples = create_sample_data()

    # Define output path
    output_dir = Path("data/dataset")
    output_file = output_dir / "final_dataset.jsonl"

    # Save dataset
    save_dataset(samples, output_file)

    # Summary
    print("\n📊 Dataset Summary:")
    courses = set(s['course'] for s in samples)
    print(f"   - Total entries: {len(samples)}")
    print(f"   - Unique courses: {len(courses)}")
    print(f"   - Courses: {', '.join(courses)}")
    print(f"   - Types: {len([s for s in samples if s['type'] == 'theory'])} theory, "
          f"{len([s for s in samples if s['type'] == 'pyq'])} PYQ")

    print("\n✨ Sample dataset ready! You can now:")
    print("   1. Initialize ChromaDB: python -m src.vector_db.chroma_client")
    print("   2. Run the backend: uvicorn src.backend_api.main:app --reload")
    print("   3. Test API endpoints with this sample data")


if __name__ == "__main__":
    main()
