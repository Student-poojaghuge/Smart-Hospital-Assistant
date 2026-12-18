from fastapi import APIRouter, HTTPException
from pathlib import Path
from functools import lru_cache


router = APIRouter(
    prefix="/medical-knowledge",
    tags=["Medical Knowledge Base"]
)


# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

FAISS_PATH = (
    BASE_DIR
    / "models"
    / "faiss"
    / "medical_knowledge.index"
)

METADATA_PATH = (
    BASE_DIR
    / "models"
    / "faiss"
    / "medical_knowledge_metadata.csv"
)


# ==================================================
# LAZY LOAD MEDICAL KNOWLEDGE RESOURCES
# ==================================================

@lru_cache(maxsize=1)
def get_medical_resources():

    try:
        import pandas as pd
        import faiss

        print("Loading Medical Knowledge Base...")

        index = faiss.read_index(str(FAISS_PATH))

        metadata = pd.read_csv(METADATA_PATH)

        print("Medical Knowledge Base loaded successfully")
        print("Total records:", len(metadata))

        return index, metadata

    except Exception as e:

        print("Error loading Medical Knowledge Base:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Medical Knowledge Base is not available"
        )


# ==================================================
# LAZY LOAD SENTENCE TRANSFORMER
# ==================================================

@lru_cache(maxsize=1)
def get_embedding_model():

    try:

        from sentence_transformers import SentenceTransformer

        print("Loading Medical Embedding Model...")

        model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        print("Medical Embedding Model loaded successfully")

        return model

    except Exception as e:

        print("Embedding model loading failed:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Medical search model is not available"
        )


# ==================================================
# GET ALL MEDICAL KNOWLEDGE
# ==================================================

@router.get("/")
def get_all_medical_knowledge():

    index, metadata = get_medical_resources()

    records = metadata.fillna("").to_dict(
        orient="records"
    )

    return {
        "message": "Medical Knowledge Base fetched successfully",
        "total_topics": len(records),
        "topics": records
    }


# ==================================================
# GET TOPIC BY ID
# ==================================================

@router.get("/{topic_id}")
def get_medical_topic(topic_id: int):

    index, metadata = get_medical_resources()

    result = metadata[
        metadata["topic_id"] == topic_id
    ]

    if result.empty:

        raise HTTPException(
            status_code=404,
            detail="Medical topic not found"
        )

    topic = result.iloc[0].fillna("").to_dict()

    return {
        "message": "Medical topic fetched successfully",
        "topic": topic
    }


# ==================================================
# SEMANTIC SEARCH
# ==================================================

@router.get("/search/query")
def search_medical_knowledge(
    query: str,
    top_k: int = 5
):

    if not query.strip():

        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty"
        )

    if top_k < 1:
        top_k = 1

    if top_k > 10:
        top_k = 10

    # Load resources only when search is requested

    index, metadata = get_medical_resources()

    model = get_embedding_model()

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    ).astype("float32")

    # Search FAISS index

    distances, indices = index.search(
        query_embedding,
        top_k
    )

    results = []

    for rank, idx in enumerate(indices[0], start=1):

        if idx < 0 or idx >= len(metadata):
            continue

        record = metadata.iloc[idx].fillna("").to_dict()

        results.append({
            "rank": rank,
            "similarity_distance": float(
                distances[0][rank - 1]
            ),
            "topic": record
        })

    return {
        "message": "Medical knowledge search completed",
        "query": query,
        "results_found": len(results),
        "results": results
    }