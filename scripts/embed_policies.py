import os
import re
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from fastembed import TextEmbedding

load_dotenv()
BASE = Path(__file__).resolve().parents[1]
model = TextEmbedding("BAAI/bge-small-en-v1.5")  # 384 dimensions

chunks = []
for path in sorted((BASE / "policies").glob("*.md")):
    text = path.read_text()
    title = re.search(r"^# (.+)$", text, re.MULTILINE).group(1)
    for part in re.split(r"(?m)^## ", text)[1:]:
        heading, _, body = part.partition("\n")
        chunks.append((title, heading.strip(), f"{title} - {heading.strip()}\n{body.strip()}"))

vectors = list(model.embed([c[2] for c in chunks]))

with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    conn.execute("DROP TABLE IF EXISTS policy_chunks")
    conn.execute("""CREATE TABLE policy_chunks (
        id BIGSERIAL PRIMARY KEY, doc_title TEXT, section TEXT,
        content TEXT, embedding vector(384))""")
    for (title, section, content), vec in zip(chunks, vectors):
        conn.execute(
            "INSERT INTO policy_chunks (doc_title, section, content, embedding) "
            "VALUES (%s, %s, %s, %s::vector)",
            (title, section, content, str([float(x) for x in vec])))
    conn.execute("GRANT SELECT ON policy_chunks TO kb_app")
    print(f"Embedded {len(chunks)} chunks")