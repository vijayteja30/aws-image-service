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
    qs = event.get("queryStringParameters") or {}
    user_id = qs.get("userId")

    if not image_id or not user_id:
        return resp(400, {"error": "Provide imageId in path and userId in query"})

    # Fetch item for s3Key
    resp_item = ddb.get_item(
        TableName=TABLE,
        Key={"PK": {"S": user_id}, "SK": {"S": image_id}},
    )
    item = resp_item.get("Item")
    if not item:
        return resp(404, {"error": "Not found"})
    
    # Delete s3 object
    s3.delete_object(Bucket=BUCKET, Key=item["s3Key"]["S"])

    # Delete ddb item
    ddb.delete_item(TableName=TABLE, Key={"PK": {"S": user_id}, "SK": {"S": image_id}})

    return resp(200, {"deleted": True, "imageId": image_id, "userId": user_id})
