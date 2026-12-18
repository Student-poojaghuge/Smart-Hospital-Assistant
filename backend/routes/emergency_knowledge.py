from fastapi import APIRouter, HTTPException
from pathlib import Path
from functools import lru_cache


router = APIRouter(
    prefix="/emergency-knowledge",
    tags=["Emergency & First-Aid Knowledge"]
)


# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

FAISS_PATH = (
    BASE_DIR
    / "models"
    / "faiss"
    / "emergency_first_aid.index"
)

METADATA_PATH = (
    BASE_DIR
    / "models"
    / "faiss"
    / "emergency_first_aid_metadata.csv"
)


# ==================================================
# LAZY LOAD METADATA
# ==================================================

@lru_cache(maxsize=1)
def get_emergency_metadata():

    try:
        import pandas as pd

        print("Loading Emergency Knowledge Metadata...")

        metadata = pd.read_csv(METADATA_PATH)

        print("Emergency Metadata loaded successfully")
        print("Total topics:", len(metadata))

        return metadata

    except Exception as e:

        print("Emergency Metadata loading failed:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Emergency Knowledge Base is not available"
        )


# ==================================================
# LAZY LOAD FAISS INDEX
# ==================================================

@lru_cache(maxsize=1)
def get_emergency_index():

    try:
        import faiss

        print("Loading Emergency FAISS Index...")

        index = faiss.read_index(str(FAISS_PATH))

        print("Emergency FAISS Index loaded successfully")
        print("Total FAISS vectors:", index.ntotal)

        return index

    except Exception as e:

        print("Emergency FAISS loading failed:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Emergency Search Index is not available"
        )


# ==================================================
# LAZY LOAD EMBEDDING MODEL
# ==================================================

@lru_cache(maxsize=1)
def get_embedding_model():

    try:

        from sentence_transformers import SentenceTransformer

        print("Loading Emergency Embedding Model...")

        model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        print("Emergency Embedding Model loaded successfully")

        return model

    except Exception as e:

        print("Emergency Embedding Model loading failed:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Emergency Search Model is not available"
        )


# ==================================================
# MEDICAL / EMERGENCY SAFETY NOTICE
# ==================================================

EMERGENCY_NOTICE = (
    "🚨 Emergency Notice: If you are experiencing severe symptoms "
    "or a medical emergency, contact local emergency services or "
    "visit the nearest hospital immediately. Do not rely only on "
    "this application."
)


# ==================================================
# GET ALL EMERGENCY TOPICS
# ==================================================

@router.get("/")
def get_all_emergency_topics():

    metadata = get_emergency_metadata()

    records = (
        metadata
        .fillna("")
        .to_dict(orient="records")
    )

    return {
        "message": (
            "Emergency & First-Aid Knowledge Base "
            "fetched successfully"
        ),
        "total_topics": len(records),
        "topics": records,
        "emergency_notice": EMERGENCY_NOTICE
    }


# ==================================================
# SEARCH EMERGENCY KNOWLEDGE
# IMPORTANT: KEEP THIS ROUTE BEFORE /{topic_id}
# ==================================================

@router.get("/search/query")
def search_emergency_knowledge(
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

    index = get_emergency_index()

    metadata = get_emergency_metadata()

    model = get_embedding_model()

    # Convert query into embedding

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    ).astype("float32")

    # Search FAISS

    distances, indices = index.search(
        query_embedding,
        top_k
    )

    results = []

    for rank, idx in enumerate(
        indices[0],
        start=1
    ):

        if idx < 0 or idx >= len(metadata):
            continue

        record = (
            metadata
            .iloc[idx]
            .fillna("")
            .to_dict()
        )

        results.append({
            "rank": rank,
            "similarity_distance": float(
                distances[0][rank - 1]
            ),
            "topic": record
        })

    return {
        "message": (
            "Emergency & First-Aid "
            "knowledge search completed"
        ),
        "query": query,
        "results_found": len(results),
        "results": results,
        "emergency_notice": EMERGENCY_NOTICE
    }


# ==================================================
# GET TOPIC BY ID
# ==================================================

@router.get("/{topic_id}")
def get_emergency_topic(topic_id: int):

    metadata = get_emergency_metadata()

    result = metadata[
        metadata["topic_id"] == topic_id
    ]

    if result.empty:

        raise HTTPException(
            status_code=404,
            detail="Emergency topic not found"
        )

    topic = (
        result
        .iloc[0]
        .fillna("")
        .to_dict()
    )

    return {
        "message": "Emergency topic fetched successfully",
        "topic": topic,
        "emergency_notice": EMERGENCY_NOTICE
    }