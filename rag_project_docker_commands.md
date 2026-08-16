# Docker Commands for RAG Assistant

## Port Configuration

Because host port `5432` is already in use, PostgreSQL is exposed on host port `5433`.

### `docker-compose.yml`

```yaml
ports:
  - "5433:5432"
```

Meaning:

```text
Windows / Host: 5433
Docker PostgreSQL: 5432
```

### `.env`

```text
DB_HOST=localhost
DB_PORT=5433
DB_NAME=ragdb
DB_USER=raguser
DB_PASSWORD=ragpassword
```

### DBeaver

```text
Host: localhost
Port: 5433
Database: ragdb
Username: raguser
Password: ragpassword
```

---

# Docker Compose Commands

Start services:

```bash
docker compose up -d
```

Check Compose services:

```bash
docker compose ps
```

Show running containers:

```bash
docker ps
```

Show all containers:

```bash
docker ps -a
```

View PostgreSQL logs:

```bash
docker compose logs postgres
```

Follow PostgreSQL logs:

```bash
docker compose logs -f postgres
```

Restart PostgreSQL:

```bash
docker compose restart postgres
```

Stop services without removing containers:

```bash
docker compose stop
```

Start previously stopped services:

```bash
docker compose start
```

Stop and remove Compose containers/network:

```bash
docker compose down
```

Recreate containers:

```bash
docker compose up -d --force-recreate
```

Build and start:

```bash
docker compose up -d --build
```

---

# PostgreSQL Container Commands

Connect to PostgreSQL:

```bash
docker exec -it rag-postgres psql -U raguser -d ragdb
```

Show container logs:

```bash
docker logs rag-postgres
```

Follow container logs:

```bash
docker logs -f rag-postgres
```

Restart container:

```bash
docker restart rag-postgres
```

Stop container:

```bash
docker stop rag-postgres
```

Start container:

```bash
docker start rag-postgres
```

Inspect container:

```bash
docker inspect rag-postgres
```

---

# PostgreSQL / psql Commands

List databases:

```sql
\l
```

List tables:

```sql
\dt
```

Describe `documents`:

```sql
\d documents
```

Describe `document_chunks`:

```sql
\d document_chunks
```

View documents:

```sql
SELECT * FROM documents;
```

View chunks:

```sql
SELECT * FROM document_chunks;
```

Count documents:

```sql
SELECT COUNT(*) FROM documents;
```

Count chunks:

```sql
SELECT COUNT(*) FROM document_chunks;
```

Check pgvector:

```sql
SELECT extversion
FROM pg_extension
WHERE extname = 'vector';
```

Check embedding dimensions:

```sql
SELECT
    id,
    embedding_dimension,
    vector_dims(embedding)
FROM document_chunks
LIMIT 10;
```

Exit PostgreSQL:

```text
\q
```

---

# Docker Volume Commands

List volumes:

```bash
docker volume ls
```

Inspect a volume:

```bash
docker volume inspect rag_postgres_data
```

The actual volume name may include the Compose project name prefix, so use `docker volume ls` first if needed.

---

# Reset Database Completely

Warning: this removes containers and volumes, including PostgreSQL data.

```bash
docker compose down -v
```

Then recreate:

```bash
docker compose up -d
```

Use `down -v` only when you intentionally want a completely fresh database.

---

# Useful Troubleshooting Commands

Check host port 5433:

```bat
netstat -ano | findstr :5433
```

Check host port 5432:

```bat
netstat -ano | findstr :5432
```

Check Docker:

```bash
docker info
```

Check Docker Compose version:

```bash
docker compose version
```

Check Docker version:

```bash
docker --version
```

Check PostgreSQL container state:

```bash
docker inspect -f "{{.State.Status}}" rag-postgres
```

---

# Normal Development Routine

Start PostgreSQL:

```bash
docker compose up -d
```

Verify:

```bash
docker compose ps
```

Activate Python virtual environment:

```bat
venv\Scripts\activate
```

Start FastAPI:

```bash
fastapi dev backend/main.py
```

Stop PostgreSQL when finished:

```bash
docker compose stop
```

---

# Fresh Start Routine

Remove containers but preserve database volume:

```bash
docker compose down
docker compose up -d
```

Delete everything including database data:

```bash
docker compose down -v
docker compose up -d
```

---

# Quick Cheat Sheet

```bash
docker compose up -d
docker compose ps
docker ps
docker ps -a
docker compose logs postgres
docker compose logs -f postgres
docker compose restart postgres
docker compose stop
docker compose start
docker compose down
docker exec -it rag-postgres psql -U raguser -d ragdb
docker logs rag-postgres
docker restart rag-postgres
docker stop rag-postgres
docker start rag-postgres
docker volume ls
docker info
```
