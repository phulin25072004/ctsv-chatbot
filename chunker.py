import json, re, os

def clean_text(text):
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    return text.strip()

def chunk_text(text, chunk_size=400, overlap=80):
    words = text.split()
    chunks, start = [], 0
    while start < len(words):
        chunk = " ".join(words[start:start + chunk_size])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def process_documents():
    with open("data/raw_docs.json", encoding="utf-8") as f:
        docs = json.load(f)
    all_chunks = []
    for doc in docs:
        text = clean_text(doc["content"])
        for i, chunk in enumerate(chunk_text(text)):
            all_chunks.append({
                "id": f"{doc['url']}__chunk{i}",
                "url": doc["url"],
                "title": doc["title"],
                "content": chunk,
            })
    os.makedirs("data", exist_ok=True)
    with open("data/chunks.json", "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)
    print(f"Tao {len(all_chunks)} chunks tu {len(docs)} trang")

if __name__ == "__main__":
    process_documents()
