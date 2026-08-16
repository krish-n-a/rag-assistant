from pgvector import Vector

from backend.services.database_service import get_connection


def save_document_chunks(
    document_name: str,
    chunks: list[str],
    embeddings: list[list[float]],
    provider: str,
    model: str
):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # Create document
            cursor.execute(
                """
                INSERT INTO documents (filename)
                VALUES (%s)
                RETURNING id
                """,
                (document_name,)
            )

            document_id = cursor.fetchone()[0]

            # Store chunks
            for index, (chunk, embedding) in enumerate(
                zip(chunks, embeddings)
            ):

                cursor.execute(
                    """
                    INSERT INTO document_chunks (
                        document_id,
                        chunk_index,
                        content,
                        embedding_provider,
                        embedding_model,
                        embedding_dimension,
                        embedding
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        document_id,
                        index,
                        chunk,
                        provider,
                        model,
                        len(embedding),
                        Vector(embedding)
                    )
                )

    return {
        "document_id": document_id,
        "stored_chunks": len(chunks)
    }