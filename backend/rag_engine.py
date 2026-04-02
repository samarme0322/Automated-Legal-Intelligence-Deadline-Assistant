import os
import chromadb
from transformers import pipeline

db_path = os.path.join(os.path.dirname(__file__), '..', 'chroma_db')
try:
    chroma_client = chromadb.PersistentClient(path=db_path)
    collection = chroma_client.get_or_create_collection(name="alida_notebooklm")
except Exception as e:
    print(f"Error initializing ChromaDB: {e}")
    collection = None

llm_pipeline = None

def init_llm():
    global llm_pipeline
    if llm_pipeline is None:
        try:
            print("Loading Generative Instruction LLM (Qwen2.5-0.5B)...")
            llm_pipeline = pipeline("text-generation", model="Qwen/Qwen2.5-0.5B-Instruct", max_new_tokens=150)
            print("Generative Pipeline Ready.")
        except Exception as e:
            print(f"Failed to load Generative RAG model: {e}")

def rewrite_summary_as_bullets(extractive_text: str) -> str:
    """Uses the Generative LLM to rewrite extractive summary into beautifully formatted Markdown bullets."""
    init_llm()
    if not llm_pipeline or not extractive_text or len(extractive_text) < 20:
        return extractive_text
        
    prompt = f"<|im_start|>system\nYou are an expert professional analyst. Rewrite the following text into 3-4 highly engaging, impressive bullet points avoiding extreme jargon. Output ONLY the bullets.<|im_end|>\n<|im_start|>user\nText:\n{extractive_text}<|im_end|>\n<|im_start|>assistant\n"
    
    try:
        output = llm_pipeline(prompt, do_sample=True, temperature=0.3)[0]['generated_text']
        response = output.split("<|im_start|>assistant\n")[-1].strip()
        return response
    except Exception as e:
        return extractive_text

def add_document_chunks(doc_id: str, text: str):
    if not text or not collection: return
    words = text.split()
    chunks = [" ".join(words[i:i+100]) for i in range(0, len(words), 100)]
    ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"doc_id": doc_id} for _ in range(len(chunks))]
    try:
        collection.add(documents=chunks, metadatas=metadatas, ids=ids)
    except: pass

def query_rag(query: str, doc_id: str) -> str:
    if not collection: return "Vector database offline."
    init_llm()

    results = collection.query(query_texts=[query], n_results=3, where={"doc_id": doc_id})
    if not results['documents'] or not results['documents'][0]:
        context = "No relevant context found in this document."
    else:
        context = " ".join(results['documents'][0])
        
    if llm_pipeline:
        prompt = f"<|im_start|>system\nYou are a highly advanced analytical agent. Answer the user's question conversationally focusing ONLY on the context below. If the context does not contain the answer, explicitly state 'The document does not explicitly state this, but...'.\nContext:\n{context}\n<|im_end|>\n<|im_start|>user\nQuestion: {query}\n<|im_end|>\n<|im_start|>assistant\n"
        try:
            out = llm_pipeline(prompt, do_sample=False, max_new_tokens=100)[0]['generated_text']
            return out.split("<|im_start|>assistant\n")[-1].strip()
        except Exception as e:
            return "Generative engine failed."
    return f"Model offline. Context: {context[:200]}..."
