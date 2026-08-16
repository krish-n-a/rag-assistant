import os

from dotenv import load_dotenv

load_dotenv()


def should_use_openai():
    return os.getenv("useOpenAPIKey", "false").lower() == "true"


def generate_openai_embeddings(chunks: list[str]):
    from openai import OpenAI

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured")

    client = OpenAI(api_key=api_key)

    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=chunks
    )

    embeddings = [
        item.embedding
        for item in response.data
    ]

    return {
        "provider": "openai",
        "model": "text-embedding-3-small",
        "embeddings": embeddings
    }


def generate_local_embeddings(chunks: list[str]):
    from sentence_transformers import SentenceTransformer

    model_name = "sentence-transformers/all-MiniLM-L6-v2"

    model = SentenceTransformer(model_name)

    embeddings = model.encode(chunks)

    return {
        "provider": "sentence-transformers",
        "model": model_name,
        "embeddings": embeddings.tolist()
    }


def generate_embeddings(chunks: list[str]):

    if not chunks:
        return {
            "provider": None,
            "model": None,
            "embeddings": []
        }

    if should_use_openai():
        print("Using OpenAI embeddings")
        return generate_openai_embeddings(chunks)

    print("Using local Sentence Transformer embeddings")
    return generate_local_embeddings(chunks)