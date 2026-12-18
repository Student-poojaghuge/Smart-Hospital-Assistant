from pathlib import Path
from functools import lru_cache


# Project paths

BASE_DIR = Path(__file__).resolve().parents[2]
FAISS_DIR = BASE_DIR / "models" / "faiss"

MEDICAL_INDEX_PATH = FAISS_DIR / "medical_knowledge.index"
MEDICAL_METADATA_PATH = FAISS_DIR / "medical_knowledge_metadata.csv"

EMERGENCY_INDEX_PATH = FAISS_DIR / "emergency_first_aid.index"
EMERGENCY_METADATA_PATH = FAISS_DIR / "emergency_first_aid_metadata.csv"


# Lazy loading: embedding model

@lru_cache(maxsize=1)
def get_embedding_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("all-MiniLM-L6-v2")


# Lazy loading: medical knowledge

@lru_cache(maxsize=1)
def get_medical_knowledge():
    import faiss
    import pandas as pd

    if not MEDICAL_INDEX_PATH.exists():
        raise FileNotFoundError(f"Medical FAISS index not found: {MEDICAL_INDEX_PATH}")

    if not MEDICAL_METADATA_PATH.exists():
        raise FileNotFoundError(f"Medical metadata not found: {MEDICAL_METADATA_PATH}")

    index = faiss.read_index(str(MEDICAL_INDEX_PATH))
    metadata = pd.read_csv(MEDICAL_METADATA_PATH)

    return index, metadata


# Lazy loading: emergency knowledge

@lru_cache(maxsize=1)
def get_emergency_knowledge():
    import faiss
    import pandas as pd

    if not EMERGENCY_INDEX_PATH.exists():
        raise FileNotFoundError(f"Emergency FAISS index not found: {EMERGENCY_INDEX_PATH}")

    if not EMERGENCY_METADATA_PATH.exists():
        raise FileNotFoundError(f"Emergency metadata not found: {EMERGENCY_METADATA_PATH}")

    index = faiss.read_index(str(EMERGENCY_INDEX_PATH))
    metadata = pd.read_csv(EMERGENCY_METADATA_PATH)

    return index, metadata


# Query embedding

def encode_query(query: str):
    model = get_embedding_model()

    return model.encode(
        [query],
        convert_to_numpy=True
    ).astype("float32")


# Search medical knowledge

def search_medical(query: str, top_k: int = 3):
    if not query or not query.strip():
        return []

    index, metadata = get_medical_knowledge()
    query_embedding = encode_query(query)

    distances, indices = index.search(query_embedding, top_k)

    results = []

    for rank, idx in enumerate(indices[0], start=1):
        if idx < 0 or idx >= len(metadata):
            continue

        record = metadata.iloc[idx].fillna("").to_dict()

        results.append({
            "rank": rank,
            "distance": float(distances[0][rank - 1]),
            "topic": record
        })

    return results


# Search emergency knowledge

def search_emergency(query: str, top_k: int = 3):
    if not query or not query.strip():
        return []

    index, metadata = get_emergency_knowledge()
    query_embedding = encode_query(query)

    distances, indices = index.search(query_embedding, top_k)

    results = []

    for rank, idx in enumerate(indices[0], start=1):
        if idx < 0 or idx >= len(metadata):
            continue

        record = metadata.iloc[idx].fillna("").to_dict()

        results.append({
            "rank": rank,
            "distance": float(distances[0][rank - 1]),
            "topic": record
        })

    return results


# Combined RAG search

def search_knowledge(query: str, top_k: int = 3):
    if not query or not query.strip():
        return {
            "medical_results": [],
            "emergency_results": []
        }

    query = query.strip()

    return {
        "medical_results": search_medical(query, top_k),
        "emergency_results": search_emergency(query, top_k)
    }


# Query classification

EMERGENCY_KEYWORDS = [
    "choking", "bleeding", "unconscious", "not breathing",
    "breathing difficulty", "heart attack", "stroke", "seizure",
    "burn", "electric shock", "poisoning", "snake bite",
    "drowning", "anaphylaxis", "severe allergic reaction",
    "fainting", "fracture", "head injury", "spinal injury",
    "heat stroke", "hypothermia", "cpr", "cardiac arrest",
    "emergency", "first aid"
]


def classify_query(query: str):
    query_lower = query.lower().strip()

    for keyword in EMERGENCY_KEYWORDS:
        if keyword in query_lower:
            return "emergency"

    return "medical"


# Classified RAG search

def classified_search(query: str, top_k: int = 3):
    query_type = classify_query(query)

    if query_type == "emergency":
        return {
            "query_type": "emergency",
            "medical_results": [],
            "emergency_results": search_emergency(query, top_k)
        }

    return {
        "query_type": "medical",
        "medical_results": search_medical(query, top_k),
        "emergency_results": []
    }