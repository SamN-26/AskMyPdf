from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from groq import Groq
from config import Config
import os

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.Client(Settings())
collection = client.get_or_create_collection("pdf_chunks")

def store_embeddings_for_pdf(pdf_id, chunks):
    embeddings = embedding_model.encode(chunks)
    ids = [f"{pdf_id}_chunk_{i}" for i in range(len(chunks))]
    metadata = [{"pdf_id": str(pdf_id)} for _ in chunks]
    collection.add(documents=chunks, embeddings=embeddings.tolist(), ids=ids, metadatas=metadata)

def retrieve_chunks(query, pdf_id, n_results=3):
    query_embedding = embedding_model.encode([query])[0].tolist()
    results = collection.query(query_embeddings=[query_embedding], n_results=n_results, where={"pdf_id": str(pdf_id)})
    return results['documents'][0] if results['documents'] else []

def generate_answer(query, chunks):
    context = "\n".join(chunks)
    client = Groq(api_key=Config.GROQ_API_KEY) 
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0.3,
        messages=[
            {"role": "system", "content": f"Use this context to answer: {context}"},
            {"role": "user", "content": query}
        ]
    )
    return response.choices[0].message.content
