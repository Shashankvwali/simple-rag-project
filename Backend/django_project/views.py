import requests
import numpy as np
from sentence_transformers import SentenceTransformer
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import psycopg2
import os

model = SentenceTransformer('all-MiniLM-L6-v2')

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")




def get_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "shaktidb"),
        database=os.environ.get("DB_NAME", "ragdb"),
        user=os.environ.get("DB_USER", "user"),
        password=os.environ.get("DB_PASSWORD", "password"),
        port=os.environ.get("DB_PORT", "5432")
    )

@csrf_exempt
def add_document(request):
    data = json.loads(request.body)
    text = data['text']

    embedding = model.encode(text).tolist()

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO documents (content, embedding) VALUES (%s, %s)",
        (text, embedding)
    )

    conn.commit()
    cur.close()
    conn.close()

    return JsonResponse({"status": "stored"})

@csrf_exempt
def query_rag(request):
    try:
        data = json.loads(request.body)
        question = data['question']

        question_embedding = model.encode(question).tolist()

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT content
            FROM documents
            ORDER BY embedding <-> %s::vector
            LIMIT 3
        """, (str(question_embedding),))

        results = cur.fetchall()
        context = "\n".join([r[0] for r in results])
        
        cur.close()
        conn.close()

        prompt = f"""
        Answer carefully using context only:

        Context:
        {context}

        Question:
        {question}
        """

        ollama_url = f"{OLLAMA_URL.rstrip('/')}/api/generate"

        print(f"Querying Ollama at: {ollama_url}")

        response = requests.post(
            ollama_url,
            json={
                "model": "qwen2.5:1.5b",  # Make sure this model matches what's pulled in Ollama
                "prompt": prompt,
                "stream": False
            }
        )
        
        if response.status_code != 200:
            return JsonResponse({"error": f"Ollama Error: {response.text}"}, status=500)

        answer = response.json()['response']
        return JsonResponse({"answer": answer})

    except Exception as e:
        print(f"Error processing query: {e}")
        return JsonResponse({"error": str(e)}, status=500)
