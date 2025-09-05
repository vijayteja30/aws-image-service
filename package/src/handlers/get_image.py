from __future__ import annotations
import os
import boto3
from src.common.utils import resp, require_env, get_client

# s3 = boto3.client("s3", endpoint_url=os.getenv("AWS_ENDPOINT_URL"))
# ddb = boto3.client("dynamodb", endpoint_url=os.getenv("AWS_ENDPOINT_URL"))

BUCKET = require_env("BUCKET_NAME")
TABLE = require_env("TABLE_NAME")

def handler(event, context):
    s3 = get_client("s3")
    ddb = get_client("dynamodb")
    path_params = event.get("pathParameters") or {}
    image_id = path_params.get("imageId")
    if not image_id:
        return resp(400, {"error": "imageId is required in path"})

    # Find item by scanning GSI or primary by user+image; for demo, we do a secondary query:
    # In practice, client should send userId; here we search by SK=image_id (costly). We keep simple: Get via query on begins_with.
    # Better: require userId in querystring for direct get.
    qs = event.get("queryStringParameters") or {}
    user_id = qs.get("userId")
    if not user_id:
        return resp(400, {"error": "Provide userId as query parameter for lookup"})

    resp_item = ddb.get_item(
        TableName=TABLE,
        Key={"PK": {"S": user_id}, "SK": {"S": image_id}},
    )
    item = resp_item.get("Item")
    if not item:
        return resp(404, {"error": "Not found"})

    key = item["s3Key"]["S"]
    url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": BUCKET, "Key": key},
        ExpiresIn=300,
    )
    return resp(200, {"downloadUrl": url, "contentType": item["contentType"]["S"]})
