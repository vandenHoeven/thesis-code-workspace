"""Preprocessing functions for Deltares LLM Extraction
1. Load DOCX files
2. Remove duplicates article's with high similarity
3. Extract publication date using `Regrex.extract_publication_date` and save as `publication_date` feature

"""

import zipfile
from pathlib import Path
from docx import Document
import json
from tqdm import tqdm
import tempfile
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
import numpy as np
from Regrex import extract_publication_date

# -------------------------
# Helper functions
# -------------------------

def extract_text_from_docx(docx_path: Path) -> str:
    """Extract all text from a DOCX file."""
    doc = Document(docx_path)
    full_text = "\n".join([p.text for p in doc.paragraphs])
    return full_text

def normalize_text(text: str) -> str:
    """Lowercase, remove punctuation, and collapse whitespace for better similarity checking."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s]", "", text)
    return text.strip()

def remove_near_duplicates_tfidf(articles: list[dict], threshold: float = 0.95) -> list[dict]:
    """
    Remove near-duplicate articles using TF-IDF char n-grams and cosine similarity.
    articles: list of dicts {"file": filename, "text": text, "norm_text": normalized text}
    """
    texts = [a["norm_text"] for a in articles]

    # Vectorize with char n-grams
    vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(5,7))
    tfidf_matrix = vectorizer.fit_transform(texts)

    # Compute cosine similarity matrix
    sim_matrix = cosine_similarity(tfidf_matrix)

    # Track duplicates
    duplicates = set()
    n = len(articles)
    for i in tqdm(range(n), desc="Checking duplicates", unit="article"):
        if i in duplicates:
            continue
        for j in range(i+1, n):
            if sim_matrix[i, j] >= threshold:
                duplicates.add(j)

    unique_articles = [a for idx, a in enumerate(articles) if idx not in duplicates]
    print(f"Removed {len(duplicates)} near-duplicate articles based on TF-IDF similarity.")
    return unique_articles

# -------------------------
# Main processing
# -------------------------

def process_zip_file(zip_path: Path, output_dir: Path):
    """Extract text from all DOCX in a zip, deduplicate, and save as JSON."""
    output_dir.mkdir(exist_ok=True)
    articles = []

    with zipfile.ZipFile(zip_path, 'r') as z:
        with tempfile.TemporaryDirectory() as tmpdir:
            z.extractall(tmpdir)
            docx_files = list(Path(tmpdir).rglob("*.docx"))

            for docx_file in tqdm(docx_files, desc=f"Processing {zip_path.name}", unit="file"):
                text = extract_text_from_docx(docx_file)
                norm_text = normalize_text(text)
                pub_date = extract_publication_date(text)
                articles.append({"file": docx_file.name, "text": text, "norm_text": norm_text, "publication_date": pub_date})

    # Remove near-duplicates within this zip using TF-IDF
    articles = remove_near_duplicates_tfidf(articles, threshold=0.95)

    #don't need normalized text in final output
    for article in articles:
        article.pop('norm_text', None)


    # Save JSON
    output_file = output_dir / f"{zip_path.stem}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(articles, f, indent=2, ensure_ascii=False)

def main():
    script_dir = Path(__file__).parent
    input_dir = script_dir / "data" / "Input"           # folder containing zip files
    output_dir = script_dir / "data" / "preproccesing input"   # folder to save JSON outputs
    output_dir.mkdir(parents=True, exist_ok=True)

    zip_files = list(input_dir.glob("*.zip"))
    for zip_file in zip_files:
        process_zip_file(zip_file, output_dir)

if __name__ == "__main__":
    main()
