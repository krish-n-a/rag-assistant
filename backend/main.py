from fastapi import FastAPI, UploadFile, File, HTTPException

from backend.services.pdf_service import extract_text_from_pdf

from backend.services.chunk_service import split_text_into_chunks

from backend.services.embedding_service import generate_embeddings

from backend.services.database_service import get_connection

from backend.services.document_service import save_document_chunks

from backend.services.search_service import search_similar_chunks

from backend.services.llm_service import generate_answer


app = FastAPI(
    title="RAG Assistant API",
    version="1.0.0"
)

@app.get("/")
def root():
    return {"message": "RAG Assistant API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # 1. Extract text
    text = extract_text_from_pdf(file.file)

    # 2. Split into chunks
    chunks = split_text_into_chunks(text)

    # 3. Generate embeddings
    embedding_result = generate_embeddings(chunks)

    embeddings = embedding_result["embeddings"]
    provider = embedding_result["provider"]
    model = embedding_result["model"]

    # 4. Store chunks + embeddings
    save_result = save_document_chunks(
        document_name=file.filename,
        chunks=chunks,
        embeddings=embeddings,
        provider=provider,
        model=model
    )

    return {
        "document_id": save_result["document_id"],
        "filename": file.filename,
        "characters_extracted": len(text),
        "total_chunks": len(chunks),
        "stored_chunks": save_result["stored_chunks"],
        "embedding_provider": provider,
        "embedding_model": model,
        "embedding_dimension": (
        len(embeddings[0]) if embeddings else 0
        )
    }

@app.get("/health/db")
def database_health():

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()

    return {
        "status": "healthy",
        "database": "postgresql",
        "result": result[0]
    }

@app.get("/search")
def search(
    query: str,
    top_k: int = 5,
    document_id: int | None = None
):

    embedding_result = generate_embeddings([query])

    embeddings = embedding_result["embeddings"]
    provider = embedding_result["provider"]
    model = embedding_result["model"]

    if not embeddings:
        raise HTTPException(
            status_code=400,
            detail="Unable to generate query embedding"
        )

    query_embedding = embeddings[0]

    results = search_similar_chunks(
        query_embedding=query_embedding,
        provider=provider,
        model=model,
        top_k=top_k,
        document_id=document_id
    )

    return {
        "query": query,
        "document_id": document_id,
        "results": results
    } 

@app.get("/documents")
def get_documents():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    id,
                    filename,
                    uploaded_at
                FROM documents
                ORDER BY uploaded_at DESC
                """
            )

            rows = cursor.fetchall()

    return [
        {
            "document_id": row[0],
            "filename": row[1],
            "uploaded_at": row[2]
        }
        for row in rows
    ]


@app.get("/ask")
def ask(
    question: str,
    top_k: int = 3,
    document_id: int | None = None
):

    # 1. Convert question into embedding
    embedding_result = generate_embeddings([question])

    embeddings = embedding_result["embeddings"]
    provider = embedding_result["provider"]
    model = embedding_result["model"]

    if not embeddings:
        raise HTTPException(
            status_code=400,
            detail="Unable to generate query embedding"
        )

    query_embedding = embeddings[0]

    # 2. Retrieve relevant chunks
    results = search_similar_chunks(
        query_embedding=query_embedding,
        provider=provider,
        model=model,
        top_k=top_k,
        document_id=document_id
    )

    if not results:
        return {
            "question": question,
            "answer": "No relevant information found.",
            "sources": []
        }

    # 3. Build context
    context_parts = []

    for result in results:
        context_parts.append(
            f"""
Document: {result["document_name"]}
Chunk: {result["chunk_index"]}

{result["content"]}
"""
        )

    context = "\n\n---\n\n".join(context_parts)

    # 4. Ask local LLM
    answer = generate_answer(
        question=question,
        context=context
    )

    # 5. Return answer + sources
    sources = [
        {
            "document_id": result["document_id"],
            "document_name": result["document_name"],
            "chunk_index": result["chunk_index"],
            "similarity": result["similarity"]
        }
        for result in results
    ]

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }

    