import json
import os
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document

DB_DIR = "chroma_db"

def build_vector_store():
    json_path = os.path.join("data", "schemes.json")
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"{json_path} dorakaledu, path check cheyandi.")

    with open(json_path, "r", encoding="utf-8") as f:
        schemes = json.load(f)

    documents = []
    for item in schemes:
        content = (
            f"Scheme Name: {item['scheme_name']}\n"
            f"Category: {item['category']}\n"
            f"Target Beneficiaries: {item['target_group']}\n"
            f"Eligibility: {item['eligibility']}\n"
            f"Benefits: {item['benefits']}\n"
            f"Required Documents: {item['documents_required']}\n"
            f"Official Website: {item['official_portal']}"
        )
        doc = Document(
            page_content=content,
            metadata={"scheme_name": item["scheme_name"], "category": item["category"]}
        )
        documents.append(doc)

    print("Embedding model load avthundi, 1 minute wait cheyandi...")
    embedding_fn = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    vector_db = Chroma.from_documents(
        documents=documents,
        embedding=embedding_fn,
        persist_directory=DB_DIR
    )
    print(f"Super! Total {len(documents)} schemes Chroma database lo save ayyayi.")
    return vector_db

def test_search(query_text: str):
    embedding_fn = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vector_db = Chroma(persist_directory=DB_DIR, embedding_function=embedding_fn)
    
    results = vector_db.similarity_search(query_text, k=1)
    print("\n--- Search Query ---")
    print(query_text)
    print("\n--- Matching Scheme Result ---")
    if results:
        print(results[0].page_content)
    else:
        print("No matching scheme found.")

if __name__ == "__main__":
    build_vector_store()
    test_search("I want loan for my business without security")
