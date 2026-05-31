"""
scripts/generate_synthetic_data.py
───────────────────────────────────
Generates additional synthetic troubleshooting articles to augment the
knowledge base. Uses the LLM to produce plausible, diverse entries.

Usage:
  python scripts/generate_synthetic_data.py --count 20 --output data/knowledge_base/synthetic.json
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from langchain_core.messages import HumanMessage, SystemMessage
from loguru import logger

from app.core.llm_factory import get_llm

DEFECT_CATEGORIES = [
    "surface_scratch", "corrosion", "crack", "dent", "porosity",
    "contamination", "misalignment", "coating_defect",
    "burn_mark", "edge_chipping", "delamination", "thread_damage",
]

SYSTEM_PROMPT = """You are a manufacturing defect expert.
Generate a troubleshooting knowledge base article in the following JSON format:
{
  "title": "Short descriptive title",
  "category": "defect_category",
  "keywords": ["keyword1", "keyword2"],
  "content": "Comprehensive article with root causes, step-by-step diagnosis, remediation, safety warnings, and escalation criteria. Minimum 400 words."
}
Respond with ONLY the raw JSON object — no markdown, no explanation."""


def generate_article(category: str) -> dict:
    llm = get_llm()
    prompt = f"Generate a defect knowledge base article for the category: '{category}'"
    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=prompt)]
    response = llm.invoke(messages)
    return json.loads(response.content.strip())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=10, help="Articles to generate")
    parser.add_argument(
        "--output",
        default="data/knowledge_base/synthetic.json",
        help="Output JSON file path",
    )
    args = parser.parse_args()

    articles = []
    for i in range(args.count):
        category = DEFECT_CATEGORIES[i % len(DEFECT_CATEGORIES)]
        logger.info(f"Generating article {i+1}/{args.count} for category: {category}")
        try:
            article = generate_article(category)
            articles.append(article)
            logger.success(f"  → '{article.get('title', 'untitled')}'")
        except Exception as exc:
            logger.warning(f"  ✗ Failed for {category}: {exc}")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(articles, f, indent=2)

    logger.success(f"Saved {len(articles)} articles to {out_path}")
    logger.info("Re-run `python scripts/ingest_docs.py` to rebuild the FAISS index.")


if __name__ == "__main__":
    main()
