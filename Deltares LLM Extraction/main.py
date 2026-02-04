import json
from pathlib import Path
from llmn_client import DeltaresLLMClient
from pydantic import BaseModel, ValidationError
from typing import List, Optional

# Try to use tqdm for nicer progress bars; fall back to simple prints if not available
try:
    from tqdm.auto import tqdm
    _USE_TQDM = True
except Exception:
    tqdm = None
    _USE_TQDM = False

# -------------------------
# Schema Definition (local copy to ensure availability)
# -------------------------
class Region(BaseModel):
    country: Optional[str] = None
    province: Optional[str] = None
    municipality: Optional[str] = None

class DroughtImpact(BaseModel):
    impact_categories: List[str]       # only the categories explicitly mentioned
    time: Optional[str] = None         # preprocessed publication_date
    region: Optional[Region] = None    # multi-level region

# -------------------------
# Configuration
# -------------------------

SCRIPT_DIR = Path(__file__).parent
DATA_DIR = SCRIPT_DIR / "data"
PREPROCESSING_INPUT_DIR = DATA_DIR / "preproccesing input"
OUTPUT_DIR = DATA_DIR / "Final output"

# Testing mode: Set these to limit processing for quick testing
TEST_MODE = True                    # Set to True to enable subset processing
MAX_JSON_FILES = 30              # Limit number of JSON files (None = all)
MAX_ARTICLES_PER_FILE = 30          # Limit articles per file (None = all)
MAX_TOTAL_ARTICLES = None          # Limit total articles across all files (None = all)
# Checkpointing settings
CHECKPOINT_FILE = OUTPUT_DIR / "checkpoint.json"
RESUME_ON_START = True  # If True and a checkpoint exists, resume processing from last checkpoint


def load_checkpoint() -> dict:
    """Load checkpoint mapping filename -> last processed article index."""
    try:
        if CHECKPOINT_FILE.exists():
            with open(CHECKPOINT_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        print(f"Warning: failed to load checkpoint: {e}")
    return {}


def save_checkpoint(cp: dict):
    """Save checkpoint to disk."""
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
            json.dump(cp, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Warning: failed to save checkpoint: {e}")
# Define your specific prompt template
EXTRACTION_PROMPT = """You are an expert information extraction system.

Task: Determine if the following text is about impacts of drought.
- If yes, extract:
  1. Impact categories (choose only from the allowed list below)
  2. Region affected at multiple levels:
     - country
     - province/state (if explicitly mentioned)
     - municipality/city (if explicitly mentioned)

Allowed impact categories:
Soil, Hydrology, Agriculture, Forestry, Wildlife and plants,
Wildfires and fire occurrence, Household water supply,
Health and society, Energy production, Industry, Tourism,
Inland waterborne transportation, Economy and technology, Other

Rules:
1. Only include explicitly mentioned impact categories. Do not invent others.
2. For region levels not mentioned, return null. Do not guess.
3. Return valid JSON only, using exactly these keys:

{{
    "impact_categories": [],
    "region": {{
        "country": null,
        "province": null,
        "municipality": null
    }}
}}

Text:
{article_text}
"""

# -------------------------
# Helper Functions
# -------------------------

def load_articles_from_json(json_file: Path) -> list[dict]:
    """Load articles from a JSON file."""
    try:
        with open(json_file, "r", encoding="utf-8") as f:
            articles = json.load(f)
        return articles
    except Exception as e:
        print(f"Error loading {json_file.name}: {e}")
        return []

def process_article(client: DeltaresLLMClient, article: dict) -> dict:
    """
    Send article to LLM and validate response with Pydantic schema.
    
    Returns a dict with: 
    - file: filename
    - original_text: the original article text
    - raw_response: response from LLM
    - validated_data: parsed Pydantic model (or None if validation failed)
    - validation_error: error message if validation failed
    """
    article_text = article.get("text", "")
    filename = article.get("file", "unknown")
    
    # Create prompt with article text
    prompt = EXTRACTION_PROMPT.format(article_text=article_text)
    
    # Get response from LLM
    raw_response = client.send_prompt(prompt, temperature=0.2, max_tokens=2048)
    
    if not raw_response:
        return {
            "file": filename,
            "original_text": article_text,
            "raw_response": "",
            "validated_data": None,
            "validation_error": "No response from LLM"
        }
    
    # Parse and validate JSON response
    try:
        # Extract JSON from response (in case there's extra text)
        import re
        json_match = re.search(r'\{.*\}', raw_response, re.DOTALL)
        if not json_match:
            raise ValueError("No valid JSON found in response")
        
        json_str = json_match.group()
        response_dict = json.loads(json_str)
        
        # Validate with Pydantic schema
        # Wrap region dict in Region model
        region_dict = response_dict.get("region", {})
        region_obj = Region(**region_dict) if region_dict else None

        # Use preprocessed publication_date
        validated_data = DroughtImpact(
            impact_categories=response_dict.get("impact_categories", []),
            region=region_obj,
            time=article.get("publication_date")  # <- NEW
)

        
        return {
            "file": filename,
            "original_text": article_text,
            "raw_response": raw_response,
            "validated_data": validated_data.model_dump(),
            "validation_error": None
        }
    
    except ValidationError as e:
        return {
            "file": filename,
            "original_text": article_text,
            "raw_response": raw_response,
            "validated_data": None,
            "validation_error": f"Validation error: {e}"
        }
    except json.JSONDecodeError as e:
        return {
            "file": filename,
            "original_text": article_text,
            "raw_response": raw_response,
            "validated_data": None,
            "validation_error": f"JSON decode error: {e}"
        }
    except Exception as e:
        return {
            "file": filename,
            "original_text": article_text,
            "raw_response": raw_response,
            "validated_data": None,
            "validation_error": f"Error: {e}"
        }

def save_results(results: list[dict], output_file: Path):
    """Save processing results to a JSON file."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    # print(f"Results saved to {output_file}")

# -------------------------
# Main Execution
# -------------------------

def main():
    # Initialize client
    client = DeltaresLLMClient()
    
    # Get available models
    models = client.get_available_models()
    if not models:
        print("No models available. Exiting.")
        return
    
    print(f"Available models: {models}")
    #client.select_model('qwen3:32b')
    client.select_model(models[3])
    # Select first model
    # if not client.select_model(models[0]):
    #     print(f"Failed to select model {models[0]}. Exiting.")
    #     return
    
    print(f"Selected model: {client.selected_model}\n")
    
    # Print test mode status
    if TEST_MODE:
        print("="*60)
        print("TEST MODE ENABLED")
        if MAX_JSON_FILES:
            print(f"  Max JSON files: {MAX_JSON_FILES}")
        if MAX_ARTICLES_PER_FILE:
            print(f"  Max articles per file: {MAX_ARTICLES_PER_FILE}")
        if MAX_TOTAL_ARTICLES:
            print(f"  Max total articles: {MAX_TOTAL_ARTICLES}")
        print("="*60 + "\n")
    
    # Check if preprocessing input directory exists
    if not PREPROCESSING_INPUT_DIR.exists():
        print(f"Preprocessing input directory not found: {PREPROCESSING_INPUT_DIR}")
        return
    
    # Load all JSON files
    json_files = list(PREPROCESSING_INPUT_DIR.glob("*.json"))
    if not json_files:
        print(f"No JSON files found in {PREPROCESSING_INPUT_DIR}")
        return
    
    # Apply MAX_JSON_FILES limit if in test mode
    if TEST_MODE and MAX_JSON_FILES:
        json_files = json_files[:MAX_JSON_FILES]
    
    print(f"Found {len(json_files)} JSON files\n")

    # Load checkpoint and previous partial results (if any)
    checkpoint = load_checkpoint() if RESUME_ON_START else {}

    # Load existing results if resuming so we don't duplicate outputs
    output_file = OUTPUT_DIR / "extraction_results.json"
    if output_file.exists():
        try:
            with open(output_file, "r", encoding="utf-8") as f:
                all_results = json.load(f)
            # Recompute counters from existing results
            total_articles = len(all_results)
            successful = sum(1 for r in all_results if r.get("validated_data"))
            failed = sum(1 for r in all_results if r.get("validation_error"))
            if checkpoint and RESUME_ON_START:
                print(f"Resuming from checkpoint: {CHECKPOINT_FILE} (processed {total_articles} articles so far)")
        except Exception as e:
            print(f"Warning: failed loading existing results: {e}")
            all_results = []
            total_articles = 0
            successful = 0
            failed = 0
    else:
        all_results = []
        total_articles = 0
        successful = 0
        failed = 0

    # Use tqdm for progress bars when available to reduce console noise
    if _USE_TQDM:
        files_iter = tqdm(json_files, desc="JSON files", unit="file")
    else:
        files_iter = json_files

    for idx, json_file in enumerate(files_iter, 1):
        if _USE_TQDM:
            # update file bar description to current filename
            try:
                files_iter.set_description(f"Processing {json_file.name}")
            except Exception:
                pass
        else:
            print(f"Processing file {idx}/{len(json_files)}: {json_file.name}...")

        articles = load_articles_from_json(json_file)

        # Apply MAX_ARTICLES_PER_FILE limit if in test mode
        if TEST_MODE and MAX_ARTICLES_PER_FILE:
            articles = articles[:MAX_ARTICLES_PER_FILE]

        # Determine resume start position for this file
        processed = int(checkpoint.get(json_file.name, 0)) if checkpoint else 0
        if processed >= len(articles):
            # already completed
            if not _USE_TQDM:
                print(f"Skipping {json_file.name}, already processed {processed}/{len(articles)} articles")
            # Nothing to do for this file
            continue

        # Create iterator over remaining articles; keep tqdm aware of full total and initial progress
        if _USE_TQDM:
            articles_slice = articles[processed:]
            articles_iter = tqdm(articles_slice, desc="articles", unit="article", leave=False, total=len(articles), initial=processed)
        else:
            articles_iter = articles[processed:]

        for i, article in enumerate(articles_iter, start=processed + 1):
            # Check if we've hit MAX_TOTAL_ARTICLES limit
            if TEST_MODE and MAX_TOTAL_ARTICLES and total_articles >= MAX_TOTAL_ARTICLES:
                if not _USE_TQDM:
                    print(f"  Reached max total articles limit ({MAX_TOTAL_ARTICLES})")
                break

            total_articles += 1
            if not _USE_TQDM:
                print(f"  Article {i}/{len(articles)}...", end=" ", flush=True)

            result = process_article(client, article)
            all_results.append(result)

            # Save checkpoint after each article so we can resume safely
            try:
                checkpoint[json_file.name] = i
                save_checkpoint(checkpoint)
                # Persist intermediate results to disk so checkpoint and results stay in sync
                try:
                    save_results(all_results, output_file)
                except Exception:
                    pass
            except Exception:
                pass

            if _USE_TQDM:
                # Update article bar with a simple status and keep counters updated
                status = "❌ Failed" if result["validation_error"] else "✓ Success"
                try:
                    articles_iter.set_postfix_str(status)
                except Exception:
                    pass
                if result["validation_error"]:
                    failed += 1
                else:
                    successful += 1
            else:
                if result["validation_error"]:
                    print("❌ Failed")
                    failed += 1
                else:
                    print("✓ Success")
                    successful += 1

        # Mark file as fully processed in the checkpoint if we completed its articles
        if len(articles) > 0 and checkpoint.get(json_file.name, 0) < len(articles):
            checkpoint[json_file.name] = len(articles)
            save_checkpoint(checkpoint)

        # Break outer loop if MAX_TOTAL_ARTICLES reached
        if TEST_MODE and MAX_TOTAL_ARTICLES and total_articles >= MAX_TOTAL_ARTICLES:
            break
    
    # Summary
    print(f"\n{'='*60}")
    print(f"PROCESSING SUMMARY")
    print(f"{'='*60}")
    print(f"Total articles: {total_articles}")
    print(f"Successfully validated: {successful}")
    print(f"Failed: {failed}")
    print(f"{'='*60}\n")
    
    # Save results
    output_file = OUTPUT_DIR / "extraction_results.json"
    save_results(all_results, output_file)

    # If processing completed fully, remove checkpoint so next run starts fresh
    try:
        if CHECKPOINT_FILE.exists():
            CHECKPOINT_FILE.unlink()
            print(f"Checkpoint removed: {CHECKPOINT_FILE}")
    except Exception:
        pass

if __name__ == "__main__":
    main()

