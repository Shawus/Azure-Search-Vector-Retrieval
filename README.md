# Azure AI Search - Vector Retrieval & RAG Template

A template project demonstrating how to build a RAG (Retrieval-Augmented Generation) pipeline using Azure AI Search with vector search capabilities. This project covers the full workflow: PDF preprocessing, index creation, data ingestion, and question-answering with multimodal (text + image) retrieval.

## Architecture Overview

```
PDF Document
    │
    ▼
preprocess_pdf_api.py  →  data/*.json (text chunks + image descriptions + embeddings)
    │
    ▼
create_index.py        →  Azure AI Search Index (vector-enabled)
    │
    ▼
insert_data.py         →  Upload documents to index
    │
    ▼
rag_answer.py          →  Query (vector search) → LLM answer generation
```

## 1. Environment Variables

Create a `.env` file with the following variables:

### Azure AI Search

| Variable | Description |
|---------|------|
| `AZURE_SEARCH_ENDPOINT` | Azure AI Search endpoint (e.g. `https://xxx.search.windows.net`) |
| `AZURE_SEARCH_INDEX` | Search index name |
| `AZURE_TENANT_ID` | Azure AD Tenant ID |
| `AZURE_CLIENT_ID` | Azure AD App (Service Principal) Client ID |
| `AZURE_CLIENT_SECRET` | Client Secret |

### Embeddings API

| Variable | Description |
|---------|------|
| `EMBEDDINGS_ENDPOINT` | Azure OpenAI Endpoint |
| `EMBEDDINGS_DEPLOYMENT` | Embedding model deployment name |
| `EMBEDDINGS_API_VERSION` | API version (e.g. `2024-02-15-preview`) |
| `EMBEDDINGS_API_KEY` | Azure OpenAI API Key |

### VLM (Vision-Language Model)

| Variable | Description |
|---------|------|
| `VLM_ENDPOINT` | Azure OpenAI Endpoint |
| `VLM_DEPLOYMENT` | Vision model deployment name |
| `VLM_API_VERSION` | API version |
| `VLM_API_KEY` | Azure OpenAI API Key |

### Example `.env`

```env
AZURE_SEARCH_ENDPOINT=https://xxx.search.windows.net
AZURE_SEARCH_INDEX=my-index
AZURE_TENANT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
AZURE_CLIENT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
AZURE_CLIENT_SECRET=your-client-secret

EMBEDDINGS_ENDPOINT=https://xxx.openai.azure.com
EMBEDDINGS_DEPLOYMENT=text-embedding-3-small
EMBEDDINGS_API_VERSION=2024-02-15-preview
EMBEDDINGS_API_KEY=your-embedding-api-key

VLM_ENDPOINT=https://xxx.openai.azure.com
VLM_DEPLOYMENT=gpt-4.1
VLM_API_VERSION=2024-02-15-preview
VLM_API_KEY=your-vlm-api-key
```

## 2. Recommended VLM Models

o4-mini > gpt-4.1 > gpt-4o

## 3. Execution Steps

**Recommended Python version: 3.10**

```bash
pip install -r requirements.txt
```

### Step 1: Create Azure AI Search Index

```bash
python create_index.py
```

Creates a vector-enabled index with fields for text content, image content, and their corresponding embedding vectors (1536 dimensions).

### Step 2: Preprocess PDF

```bash
python preprocess_pdf_api.py
```

Sends a PDF to a document extraction API and saves the structured output (text chunks, image descriptions, embeddings) as JSON in the `data/` folder.

> **Note:** Update the `pdf_path` variable in the script before running. A sample output (`data/7-11.json`) is included for reference.

### Step 3: Insert Data into Azure AI Search

```bash
python insert_data.py
```

Reads all JSON files in `data/` and uploads the flattened documents (text chunks + image chunks with vectors) to the Azure AI Search index.

### Step 4: Run RAG Q&A

```bash
python rag_answer.py
```

Interactive loop: enter a question → vector search retrieves relevant chunks → VLM generates an answer using retrieved context (text + images).

## 4. Data Format

The preprocessed JSON (`data/*.json`) follows this schema:

| Field | Type | Description |
|-------|------|-------------|
| `file_name` | `string` | Source file name |
| `text_chunk_id` | `list<string>` | Unique ID per text chunk |
| `text_string` | `list<string>` | Extracted text content per page |
| `img_reference` | `list<list<dict>>` | Text-to-image associations |
| `text_embedding` | `list<list<float>>` | Text embedding vectors (1536-dim) |
| `image_chunk_id` | `list<string>` | Unique ID per image |
| `image_string` | `list<string>` | Image descriptions (from VLM) |
| `image_path` | `list<string>` | Image URLs |
| `image_page_index` | `list<int>` | Page index for each image |
| `image_embedding` | `list<list<float>>` | Image embedding vectors (1536-dim) |
| `pdf_layout` | `string` | Layout PDF URL |