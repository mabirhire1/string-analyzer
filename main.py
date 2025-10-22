from fastapi import FastAPI, HTTPException, Query, Request
from pydantic import BaseModel
from datetime import datetime, timezone
import hashlib
from typing import Dict, List, Optional
import re

app = FastAPI(title="String Analyzer API")

# In-memory storage
db = {}

# -----------------------------
# Models
# -----------------------------
class StringInput(BaseModel):
    value: str


# -----------------------------
# Utility functions
# -----------------------------
def compute_properties(value: str) -> Dict:
    cleaned_value = value.lower().replace(" ", "")
    is_palindrome = cleaned_value == cleaned_value[::-1]
    length = len(value)
    unique_characters = len(set(value))
    word_count = len(value.split())
    sha256_hash = hashlib.sha256(value.encode("utf-8")).hexdigest()
    char_freq = {}
    for c in value:
        char_freq[c] = char_freq.get(c, 0) + 1

    return {
        "length": length,
        "is_palindrome": is_palindrome,
        "unique_characters": unique_characters,
        "word_count": word_count,
        "sha256_hash": sha256_hash,
        "character_frequency_map": char_freq
    }


# -----------------------------
# Routes
# -----------------------------

@app.post("/strings", status_code=201)
def create_or_analyze_string(payload: StringInput):
    if not isinstance(payload.value, str):
        raise HTTPException(status_code=422, detail="Value must be a string")

    sha256_hash = hashlib.sha256(payload.value.encode("utf-8")).hexdigest()

    if sha256_hash in db:
        raise HTTPException(status_code=409, detail="String already exists in the system")

    properties = compute_properties(payload.value)
    record = {
        "id": sha256_hash,
        "value": payload.value,
        "properties": properties,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    db[sha256_hash] = record
    return record


@app.get("/strings/{string_value}")
def get_specific_string(string_value: str):
    sha256_hash = hashlib.sha256(string_value.encode("utf-8")).hexdigest()
    if sha256_hash not in db:
        raise HTTPException(status_code=404, detail="String not found")
    return db[sha256_hash]


@app.get("/strings")
def get_all_strings(
    is_palindrome: Optional[bool] = None,
    min_length: Optional[int] = None,
    max_length: Optional[int] = None,
    word_count: Optional[int] = None,
    contains_character: Optional[str] = None
):
    results = list(db.values())

    # Apply filters
    if is_palindrome is not None:
        results = [r for r in results if r["properties"]["is_palindrome"] == is_palindrome]
    if min_length is not None:
        results = [r for r in results if r["properties"]["length"] >= min_length]
    if max_length is not None:
        results = [r for r in results if r["properties"]["length"] <= max_length]
    if word_count is not None:
        results = [r for r in results if r["properties"]["word_count"] == word_count]
    if contains_character is not None:
        if len(contains_character) != 1:
            raise HTTPException(status_code=400, detail="contains_character must be a single character")
        results = [r for r in results if contains_character in r["value"]]

    filters_applied = {
        "is_palindrome": is_palindrome,
        "min_length": min_length,
        "max_length": max_length,
        "word_count": word_count,
        "contains_character": contains_character
    }

    return {
        "data": results,
        "count": len(results),
        "filters_applied": {k: v for k, v in filters_applied.items() if v is not None}
    }


@app.get("/strings/filter-by-natural-language")
def filter_by_natural_language(query: str = Query(..., description="Natural language query like 'all single word palindromic strings'")):
    query_lower = query.lower()
    filters = {}

    if "palindromic" in query_lower:
        filters["is_palindrome"] = True
    if "longer than" in query_lower:
        match = re.search(r"longer than (\d+)", query_lower)
        if match:
            filters["min_length"] = int(match.group(1)) + 1
    if "single word" in query_lower:
        filters["word_count"] = 1
    if "containing the letter" in query_lower or "contain the letter" in query_lower:
        match = re.search(r"letter (\w)", query_lower)
        if match:
            filters["contains_character"] = match.group(1)
    if "containing the first vowel" in query_lower:
        filters["contains_character"] = "a"

    if not filters:
        raise HTTPException(status_code=400, detail="Unable to parse natural language query")

    # Apply filters
    results = list(db.values())
    if "is_palindrome" in filters:
        results = [r for r in results if r["properties"]["is_palindrome"] == filters["is_palindrome"]]
    if "min_length" in filters:
        results = [r for r in results if r["properties"]["length"] >= filters["min_length"]]
    if "word_count" in filters:
        results = [r for r in results if r["properties"]["word_count"] == filters["word_count"]]
    if "contains_character" in filters:
        results = [r for r in results if filters["contains_character"] in r["value"]]

    return {
        "data": results,
        "count": len(results),
        "interpreted_query": {
            "original": query,
            "parsed_filters": filters
        }
    }


@app.delete("/strings/{string_value}", status_code=204)
def delete_string(string_value: str):
    sha256_hash = hashlib.sha256(string_value.encode("utf-8")).hexdigest()
    if sha256_hash not in db:
        raise HTTPException(status_code=404, detail="String not found")
    del db[sha256_hash]
    return
