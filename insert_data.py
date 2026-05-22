import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

tenant_id = os.getenv("AZURE_TENANT_ID")
client_id = os.getenv("AZURE_CLIENT_ID")
client_secret = os.getenv("AZURE_CLIENT_SECRET")

endpoint = os.environ["AZURE_SEARCH_ENDPOINT"]
index_name = os.environ["AZURE_SEARCH_INDEX"]


def get_token():
    url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
    data = {
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "client_credentials",
        "scope": "https://search.azure.com/.default",
    }
    r = requests.post(url, data=data)
    return r.json()["access_token"]


def flatten_record(record):
    docs = []
    file_name = record.get("file_name")

    text_ids = record.get("text_chunk_id", [])
    text_strings = record.get("text_string", [])
    text_vectors = record.get("text_embedding", [])

    image_ids = record.get("image_chunk_id", [])
    image_strings = record.get("image_string", [])
    image_vectors = record.get("image_embedding", [])
    img_refs = record.get("img_reference", [])

    for i, cid in enumerate(text_ids):
        img_urls = [""]
        if img_refs[i]:
            img_urls = [i.get("img_path") for i in img_refs[i]]

        content = text_strings[i]
        page_index = int(content[content.index("Page ") + 5 : content.index("\n") - 1])
        d = {
            "id": cid,
            "file_name": file_name,
            "chunk_type": "text",
            "chunk_id": cid,
            "page_index": page_index,
            "content": text_strings[i],
            "image_url": img_urls,
            "text_vector": text_vectors[i],
            "image_vector": [],
        }
        docs.append(d)

    for i, cid in enumerate(image_ids):
        d = {
            "id": cid,
            "file_name": file_name,
            "chunk_type": "image",
            "chunk_id": cid,
            "page_index": record["image_page_index"][i],
            "content": record["image_string"][i],
            "image_url": [record["image_path"][i]],
            "text_vector": [],
            "image_vector": image_vectors[i],
        }
        docs.append(d)

    # docs template
    # {
    #     "value": [
    #     {
    #         "id": "7-11_txt_p000_0",
    #         "file_name": "7-11.pdf",
    #         "chunk_type": "text",
    #         "chunk_id": "7-11_txt_p000_0",
    #         "page_index": 0,
    #         "content": "Page 0:\n加速資料應用與方案整合...",
    #         "image_url": ["https://...5a7f71a0.jpg"],
    #         "text_vector": [0.0218, -0.0220, 0.0051, ...],
    #         "image_vector": []
    #     },
    #     {
    #         "id": "7-11_txt_p001_0",
    #         "file_name": "7-11.pdf",
    #         "chunk_type": "text",
    #         "chunk_id": "7-11_txt_p001_0",
    #         "page_index": 1,
    #         "content": "Page 1:\nIoTSuite, AloT 應用開發套件...",
    #         "image_url": ["https://...f480a100.jpg", "https://...1e3d957d.jpg", "https://...65eb2dc2.jpg"],
    #         "text_vector": [-0.0187, -0.0205, 0.0302, ...],
    #         "image_vector": []
    #     },
    #     # // ... 3 more text records ...
    #     {
    #         "id": "7-11_img_p000_0",
    #         "file_name": "7-11.pdf",
    #         "chunk_type": "image",
    #         "chunk_id": "7-11_img_p000_0",
    #         "page_index": 0,
    #         "content": "The image features a technology-themed composition...",
    #         "image_url": ["https://...5a7f71a0.jpg"],
    #         "text_vector": [],
    #         "image_vector": [0.0007, -0.0221, -0.0002, ...]
    #     }
    #     # ... 13 more image records ...
    #     ]
    # }
    

    return docs


def upload_docs(docs, token):
    url = f"{endpoint}/indexes/{index_name}/docs/index?api-version=2025-09-01"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    payload = {"value": docs}
    r = requests.post(url, headers=headers, data=json.dumps(payload))
    return r.status_code, r.text


def process_file(path, token):
    with open(path, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    docs = []
    for record in raw["data"]:
        docs.extend(flatten_record(record))
    return upload_docs(docs, token)


def process_all():
    token = get_token()
    folder = "data"
    for file in os.listdir(folder):
        if file.endswith(".json"):
            p = os.path.join(folder, file)
            code, msg = process_file(p, token)
            print(file, code)


if __name__ == "__main__":
    process_all()
