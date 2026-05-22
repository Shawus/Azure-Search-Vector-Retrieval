import os
import sys
import json
import time
import requests

from dotenv import load_dotenv

load_dotenv()


def poll_status(job_id, pdf_path, timeout=1200):
    """查詢任務狀態直到完成或超時"""
    idx, spinner = 0, ["/", "-", "\\", "|"]
    start_time = time.time()
    filename, _ = os.path.splitext(os.path.basename(pdf_path))

    while True:
        status_check_url = "..." # pdf info extraction api module status check url
        resp = requests.get(
            status_check_url,
            params={"job_id": job_id},
        )
        if resp.status_code != 200:
            print("Failed to query status:", resp.text)
            return
        data = resp.json()
        sys.stdout.write(
            f"\r[{job_id[:8]}] {spinner[idx % 4]} Status: {data.get('status')} "
        )
        idx += 1

        if data.get("status") in ["completed", "failed", "not_found"]:
            print("Final result:", data)
            with open(f"data/{filename}.json", "w", encoding="utf-8-sig") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            return
        if time.time() - start_time > timeout:
            print("Timeout waiting for job completion.")
            return
        time.sleep(1)


def test_single_pdf(pdf_path):
    """測試 url as certain pdf info extraction api module"""
    headers = {
        "X-Azure-Embeddings-API-Key": os.environ["EMBEDDINGS_API_KEY"],
        "X-Azure-Vision-API-Key": os.environ["VLM_API_KEY"],
    }

    data = {
        "project_name": os.environ["AZURE_SEARCH_INDEX"],
        "embeddings_endpoint": os.environ["EMBEDDINGS_ENDPOINT"],
        "embeddings_deployment": os.environ["EMBEDDINGS_DEPLOYMENT"],
        "embeddings_api_version": os.environ["EMBEDDINGS_API_VERSION"],
        "chat_endpoint": os.environ["VLM_ENDPOINT"],
        "chat_deployment": os.environ["VLM_DEPLOYMENT"],
        "chat_api_version": os.environ["VLM_API_VERSION"],
    }

    files = {
        "file": (os.path.basename(pdf_path), open(pdf_path, "rb"), "application/pdf")
    }

    url = "..." # pdf info extraction api module url
    print("Uploading single PDF...")
    resp = requests.post(
        url,
        headers=headers,
        files=files,
        data=data,
    )
    if resp.status_code != 200:
        print("Upload failed:", resp.text)
        return
    job_id = resp.json()["job_id"]
    print(f"Job ID: {job_id}")
    poll_status(job_id, pdf_path)


if __name__ == "__main__":

    pdf_path = "7-11.pdf"
    test_single_pdf(pdf_path)
