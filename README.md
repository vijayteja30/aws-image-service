# Serverless Image Service (LocalStack)

This project implements a serverless API (like a tiny Instagram backend module) using API Gateway, Lambda, S3, and DynamoDB — designed to run locally on **LocalStack**.

## Features
- **POST /images** – Upload an image (base64) with metadata; stores the binary in S3 and metadata in DynamoDB.
- **GET /images** – List images; supports filters `userId` (required), optional `tag` and `from`/`to` (ISO timestamps) ranges.
- **GET /images/{imageId}** – Returns a short-lived pre-signed S3 URL to view/download the image.
- **DELETE /images/{imageId}** – Deletes the image and its metadata.

Language: **Python 3.11** (compatible with 3.9+).

> This satisfies the requirements in the assignment PDF: CRUD-ish APIs for images using API Gateway + Lambda + S3 + DynamoDB, unit tests, and API docs, with LocalStack for development.

## Quick Start

### 1) Prereqs
- Docker & docker-compose
- Python 3.9+ and `pip`
- AWS CLI v2 (for deploying to LocalStack)
- (Optional) `jq` for nicer CLI output

### 2) Start LocalStack
```bash
docker compose up -d
# wait a few seconds for LocalStack to be ready (check logs if needed)
```

### 3) Create and Deploy the Stack (to LocalStack)
Install dependencies for packaging Lambda:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Package & deploy via CloudFormation to LocalStack:
```bash
# Package Lambdas into a local S3 bucket inside LocalStack (created if not present)
./scripts/deploy.sh
```

The script will:
- Create a packaging bucket (`cf-packages`),
- Upload the Lambda artifacts,
- Deploy the CloudFormation stack (`image-api`),
- Print the **REST API invoke URL**.

### 4) Try the API

Set a helper var with your API's base URL (script prints it too):
```bash
export API_URL=$(./scripts/get-api-url.sh)
echo $API_URL
```

**Upload an image**
```bash
# Example: upload a tiny PNG (base64); replace <BASE64_DATA> accordingly.
curl -s -X POST "$API_URL/images" -H "Content-Type: application/json" -d '{
  "userId": "user-123",
  "contentType": "image/png",
  "imageBase64": "<BASE64_DATA>",
  "metadata": {
    "title": "My First Pic",
    "tags": ["selfie","test"]
  }
}' | jq
```

**List images (filter by userId, optional tag and date range)**
```bash
curl -s "$API_URL/images?userId=user-123&tag=selfie" | jq
```

**Get a pre-signed URL**
```bash
# Use an imageId from the list response
curl -s "$API_URL/images/<imageId>" | jq
```

**Delete an image**
```bash
curl -s -X DELETE "$API_URL/images/<imageId>" | jq
```

## Run Test Scripts
```bash
# run tests from root folder
PYTHONPATH=. pytest -q tests
```

---

## Project Structure
```
.
├─ docker-compose.yml              # LocalStack
├─ template.yaml                   # CloudFormation (resources + API + Lambda wiring)
├─ requirements.txt                # Lambda deps (boto3 provided by AWS, but we include for LocalStack/tests)
├─ src/
│  ├─ common/
│  │  └─ utils.py                  # shared utility (response/json, id/time helpers)
│  └─ handlers/
│     ├─ upload_image.py
│     ├─ list_images.py
│     ├─ get_image.py
│     └─ delete_image.py
├─ tests/
│  ├─ conftest.py
│  ├─ test_upload.py
│  ├─ test_list.py
│  ├─ test_get.py
│  └─ test_delete.py
└─ scripts/
   ├─ deploy.sh
   ├─ get-api-url.sh
   └─ teardown.sh
```

## Notes & Design Choices
- **DynamoDB schema**: `PK = userId`, `SK = imageId`. We also maintain a GSI (`GSI1`) with `tag` as partition key and `createdAt` as sort key to support tag + time-range listing without scans.
- **S3 key**: `userId/imageId` for easy partitioning.
- **Idempotency**: If the same `imageId` is supplied (optional), we upsert metadata; otherwise we generate a new UUID v4.
- **Security**: In production you would authenticate the caller and derive `userId` from identity. Here it's a request field for simplicity.
- **Validation**: Minimal schema validation; production should enforce stronger payload constraints and limits.
- **Unit tests**: Use `moto` to simulate AWS services for fast local tests without Docker.

## Teardown
```bash
./scripts/teardown.sh
docker compose down
```

