from pgvector import Vector

from backend.services.database_service import get_connection


def search_similar_chunks(
    query_embedding: list[float],
    provider: str,
    model: str,
    top_k: int = 5,
    document_id: int | None = None
):

    dimension = len(query_embedding)

    vector_type = f"vector({dimension})"

    sql = f"""
        SELECT
            dc.id,
            dc.document_id,
            d.filename,
            dc.chunk_index,
            dc.content,
            1 - (
                dc.embedding::{vector_type} <=> %s
            ) AS similarity
        FROM document_chunks dc
        JOIN documents d
            ON d.id = dc.document_id

        WHERE dc.embedding_provider = %s
          AND dc.embedding_model = %s
          AND dc.embedding_dimension = %s
    """

    params = [
        Vector(query_embedding),
        provider,
        model,
        dimension
    ]

    if document_id is not None:
        sql += """
            AND dc.document_id = %s
        """

        params.append(document_id)

    sql += f"""
        ORDER BY
            dc.embedding::{vector_type} <=> %s
        LIMIT %s
    """

    params.append(Vector(query_embedding))
    params.append(top_k)

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                sql,
                tuple(params)
            )

            rows = cursor.fetchall()

    return [
        {
            "chunk_id": row[0],
            "document_id": row[1],
            "document_name": row[2],
            "chunk_index": row[3],
            "content": row[4],
            "similarity": float(row[5])
        }
        for row in rows
    ]