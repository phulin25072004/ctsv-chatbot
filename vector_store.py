import json, time, os
import chromadb
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
EMBED_MODEL = "models/text-embedding-004"

class VectorStore:
    def __init__(self, collection_name="ctsv_knowledge"):
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def _embed(self, texts):
        embeddings = []
        for i, text in enumerate(texts):
            while True:
                try:
                    result = genai.embed_content(
                        model=EMBED_MODEL,
                        content=text,
                        task_type="retrieval_document"
                    )
                    embeddings.append(result["embedding"])
                    break
                except Exception as e:
                    if "429" in str(e) or "quota" in str(e).lower():
                        print(f"Rate limit, cho 10s... ({i+1}/{len(texts)})")
                        time.sleep(10)
                    else:
                        print(f"Loi embed: {e}")
                        embeddings.append([0.0] * 768)
                        break
        return embeddings

    def index_chunks(self, chunks_path="data/chunks.json", batch_size=20):
        with open(chunks_path, encoding="utf-8") as f:
            chunks = json.load(f)
        existing_ids = set(self.collection.get()["ids"])
        chunks = [c for c in chunks if c["id"] not in existing_ids]
        print(f"Can index {len(chunks)} chunks moi...")
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            embeddings = self._embed([c["content"] for c in batch])
            self.collection.upsert(
                ids=[c["id"] for c in batch],
                embeddings=embeddings,
                documents=[c["content"] for c in batch],
                metadatas=[{"url": c["url"], "title": c["title"]} for c in batch]
            )
            print(f"{min(i+batch_size, len(chunks))}/{len(chunks)} indexed")
            time.sleep(1)
        print("Hoan thanh indexing!")

    def search(self, query, top_k=5):
        result = genai.embed_content(
            model=EMBED_MODEL,
            content=query,
            task_type="retrieval_query"
        )
        results = self.collection.query(
            query_embeddings=[result["embedding"]],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        return [
            {"content": doc, "url": meta["url"],
             "title": meta["title"], "score": round(1 - dist, 3)}
            for doc, meta, dist in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0]
            )
        ]

if __name__ == "__main__":
    vs = VectorStore()
    vs.index_chunks()
