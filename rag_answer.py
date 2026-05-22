import os
import json
import base64
import requests
from dotenv import load_dotenv
from openai import AzureOpenAI
from azure.search.documents import SearchClient
from azure.identity import ClientSecretCredential
from azure.search.documents.models import VectorizedQuery

load_dotenv()


client = AzureOpenAI(
    api_key=os.getenv("VLM_API_KEY"),
    azure_endpoint=os.getenv("VLM_ENDPOINT"),
    api_version=os.getenv("VLM_API_VERSION"),
)
emb_client = AzureOpenAI(
    api_key=os.getenv("EMBEDDINGS_API_KEY"),
    azure_endpoint=os.getenv("EMBEDDINGS_ENDPOINT"),
    api_version=os.getenv("EMBEDDINGS_API_VERSION"),
)


system_prompt = """
...
"""


def embedding_query(query):
    return (
        emb_client.embeddings.create(
            input=query, model=os.environ["EMBEDDINGS_DEPLOYMENT"]
        )
        .data[0]
        .embedding
    )


def fetch_image_base64(url):
    try:
        raw = requests.get(url, timeout=10).content
        return base64.b64encode(raw).decode()
    except:
        return None


def build_messages(question, results):
    user_content_blocks = []

    for r in results:
        chunk_type = r.get("chunk_type")
        content = r.get("content", "")
        image_urls = r.get("image_url", [])

        if not isinstance(image_urls, list):
            image_urls = []

        valid_urls = [u for u in image_urls if isinstance(u, str) and u.strip()]

        if content:
            user_content_blocks.append({"type": "text", "text": content})

        for url in valid_urls:
            user_content_blocks.append({"type": "image_url", "image_url": {"url": url}})

    user_content_blocks.append({"type": "text", "text": question})

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content_blocks},
    ]
    return messages


def vector_search(question):
    vector_query = [
        VectorizedQuery(
            vector=embedding_query(question),
            k_nearest_neighbors=5,
            fields="text_vector",
        )
    ]
    data = search_client.search(
        search_text=q,
        vector_queries=vector_query,
        top=3,
    )
    hits = []
    for d in data:
        # You can change the threshold
        if d["@search.score"] > 0.02:
            hits.append(d)
    return hits


def ask(question):
    hits = vector_search(question)
    messages = build_messages(question, hits)

    res = client.chat.completions.create(
        model=os.getenv("VLM_DEPLOYMENT"),
        messages=messages,
    )
    return res.choices[0].message.content


if __name__ == "__main__":
    credential = ClientSecretCredential(
        tenant_id=os.environ["AZURE_TENANT_ID"],
        client_id=os.environ["AZURE_CLIENT_ID"],
        client_secret=os.environ["AZURE_CLIENT_SECRET"],
    )

    search_client = SearchClient(
        endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
        index_name=os.environ["AZURE_SEARCH_INDEX"],
        credential=credential,
    )

    while True:
        q = input("Q: ").strip()
        if q:

            answer = ask(q)
            print(answer)
