import os
import requests
import json
from dotenv import load_dotenv


def get_token():
    url = f"https://login.microsoftonline.com/{os.environ['AZURE_TENANT_ID']}/oauth2/v2.0/token"
    data = {
        "client_id": os.environ["AZURE_CLIENT_ID"],
        "client_secret": os.environ["AZURE_CLIENT_SECRET"],
        "grant_type": "client_credentials",
        "scope": "https://search.azure.com/.default",
    }
    r = requests.post(url, data=data)
    return r.json()["access_token"]


if __name__ == "__main__":
    load_dotenv()
    index_name = os.environ["AZURE_SEARCH_INDEX"]

    access_token = get_token()

    schema = {
        "name": index_name,
        "fields": [
            {"name": "id", "type": "Edm.String", "key": True},
            {"name": "file_name", "type": "Edm.String", "searchable": True},
            {"name": "chunk_type", "type": "Edm.String", "filterable": True},
            {"name": "chunk_id", "type": "Edm.String", "filterable": True},
            {
                "name": "page_ind ex",
                "type": "Edm.Int32",
                "filterable": True,
                "sortable": True,
            },
            {"name": "content", "type": "Edm.String", "searchable": True},
            {"name": "image_url", "type": "Collection(Edm.String)"},
            {
                "name": "text_vector",
                "type": "Collection(Edm.Single)",
                "dimensions": 1536,
                "vectorSearchProfile": "vec_profile",
            },
            {
                "name": "image_vector",
                "type": "Collection(Edm.Single)",
                "dimensions": 1536,
                "vectorSearchProfile": "vec_profile",
            },
        ],
        "vectorSearch": {
            "algorithms": [{"name": "vec_algo", "kind": "hnsw"}],
            "profiles": [{"name": "vec_profile", "algorithm": "vec_algo"}],
        },
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}",
    }

    url = f"{os.environ['AZURE_SEARCH_ENDPOINT']}/indexes/{index_name}?api-version=2025-09-01"
    res = requests.put(url, headers=headers, data=json.dumps(schema))

    print(res.status_code)
