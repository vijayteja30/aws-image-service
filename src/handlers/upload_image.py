from __future__ import annotations
import json, os
import boto3
from pydantic import BaseModel, Field, ValidationError, field_validator
from typing import List, Optional
from src.common.utils import resp, now_iso, new_id, require_env, decode_base64, get_client
import logging

# s3 = boto3.client("s3", endpoint_url=os.getenv("AWS_ENDPOINT_URL"))
# ddb = boto3.client("dynamodb", endpoint_url=os.getenv("AWS_ENDPOINT_URL"))
logger = logging.getLogger(__name__)


BUCKET = require_env("BUCKET_NAME")
TABLE = require_env("TABLE_NAME")

class Meta(BaseModel):
    title: Optional[str] = None
    tags: List[str] = Field(default_factory=list)

class UploadPayload(BaseModel):
    userId: str
    imageBase64: str
    contentType: str
    imageId: Optional[str] = None
    metadata: Meta = Field(default_factory=Meta)

    @field_validator('contentType')
    def content_type_must_be_image(cls, v):
        if not v.startswith("image/"):
            raise ValueError("contentType must start with image/")
        return v

def handler(event, context):
    s3 = get_client("s3")
    ddb = get_client("dynamodb")
    try:
        body = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            body = base64.b64decode(body).decode()
        data = json.loads(body)
        logger.info(f"Payload data is===> {data}")
        payload = UploadPayload(**data)
    except (json.JSONDecodeError, ValidationError) as e:
        return resp(400, {"error": "Invalid payload", "detail": str(e)})

    image_id = payload.imageId or new_id()
    key = f"{payload.userId}/{image_id}"
    now = now_iso()

    # Put object
    binary = decode_base64(payload.imageBase64)
    s3.put_object(Bucket=BUCKET, Key=key, Body=binary, ContentType=payload.contentType)

    # Put metadata
    item = {
        "PK": {"S": payload.userId},
        "SK": {"S": image_id},
        "userId": {"S": payload.userId},
        "imageId": {"S": image_id},
        "s3Key": {"S": key},
        "contentType": {"S": payload.contentType},
        "createdAt": {"S": now},
        "updatedAt": {"S": now},
        "title": {"S": payload.metadata.title or ""},
        "tags": {"SS": list(set(payload.metadata.tags))} if payload.metadata.tags else {"SS": []},
        # For GSI1: tag -> createdAt
        "GSI1PK": {"S": (payload.metadata.tags[0] if payload.metadata.tags else "_")},
        "GSI1SK": {"S": now},
    }
    ddb.put_item(TableName=TABLE, Item=item)

    return resp(201, {"imageId": image_id, "userId": payload.userId, "createdAt": now, "s3Key": key})
