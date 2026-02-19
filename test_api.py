import requests
import json
import time

base_url = 'http://localhost:8000'

def test_add_document():
    print("Testing /add_document/...")
    url = f'{base_url}/add_document/'
    data = {'text': 'RAG stands for Retrieval Augmented Generation.'}
    headers = {'Content-Type': 'application/json'}
    try:
        response = requests.post(url, json=data, headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_query_rag():
    print("\nTesting /query_rag/...")
    url = f'{base_url}/query_rag/'
    data = {'question': 'What is RAG?'}
    headers = {'Content-Type': 'application/json'}
    try:
        response = requests.post(url, json=data, headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_add_document()
    time.sleep(1)
    test_query_rag()
