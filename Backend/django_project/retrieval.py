import json
import requests
import psycopg2
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="your_database",
        user="your_user",
        password="your_password"
    )

@csrf_exempt
def query_rag(request):
    data = json.loads(request.body)
    question = data['question']

    question_embedding = model.encode(question).tolist()

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT content
        FROM documents
        ORDER BY embedding <-> %s
        LIMIT 3
    """, (question_embedding,))

    results = cur.fetchall()
    context = "\n".join([r[0] for r in results])

    prompt = f"""
    Answer using context only:

    Context:
    {context}

    Question:
    {question}
    """

    response = requests.post(
        "http://ollama:11434/api/generate",
        json={
            "model": "qwen2.5:1.5b",
            "prompt": prompt,
            "stream": False
        }
    )

    answer = response.json()['response']

    return JsonResponse({"answer": answer})
