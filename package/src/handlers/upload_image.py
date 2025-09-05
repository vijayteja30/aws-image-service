from __future__ import annotations
import json, os, base64, logging
from pydantic import BaseModel, Field, ValidationError, field_validator
from typing import List, Optional
from src.common.utils import resp, now_iso, new_id, require_env, decode_base64, get_client

logger = logging.getLogger(__name__)


class Meta(BaseModel):
    title: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class UploadPayload(BaseModel):
    userId: str
    imageBase64: str
    contentType: str
    imageId: Optional[str] = None
    metadata: Meta = Field(default_factory=Meta)

    @field_validator("contentType")
    def content_type_must_be_image(cls, v):
        if not v.startswith("image/"):
            raise ValueError("contentType must start with image/")
        return v


def handler(event, context):
    s3 = get_client("s3")
    ddb = get_client("dynamodb")

    BUCKET = require_env("BUCKET_NAME")
    TABLE = require_env("TABLE_NAME")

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

    # Upload binary
    binary = decode_base64(payload.imageBase64)
    s3.put_object(Bucket=BUCKET, Key=key, Body=binary, ContentType=payload.contentType)

    # Clean tags (no empty strings)
    clean_tags = [t for t in (payload.metadata.tags or []) if t.strip()]

    # Build DynamoDB item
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
        "GSI1PK": {"S": (clean_tags[0] if clean_tags else "_")},
        "GSI1SK": {"S": now},
    }

    if clean_tags:
        item["tags"] = {"SS": list(set(clean_tags))}

    ddb.put_item(TableName=TABLE, Item=item)

    return resp(
        201,
        {
            "imageId": image_id,
            "userId": payload.userId,
            "createdAt": now,
            "s3Key": key,
        },
    )
