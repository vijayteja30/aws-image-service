from __future__ import annotations
import os, urllib.parse
import boto3
from src.common.utils import resp, require_env, get_client

# ddb = boto3.client("dynamodb", endpoint_url=os.getenv("AWS_ENDPOINT_URL"))
TABLE = require_env("TABLE_NAME")

def handler(event, context):
    ddb = get_client("dynamodb")
    qs = event.get("queryStringParameters") or {}
    user_id = qs.get("userId")
    tag = qs.get("tag")
    date_from = qs.get("from")
    date_to = qs.get("to")

    if not user_id and not tag:
        return resp(400, {"error": "Provide userId or tag to filter"})

    # If tag provided, query GSI1 (tag => createdAt range)
    if tag:
        key_expr = "GSI1PK = :t"
        expr_vals = {":t": {"S": tag}}
        if date_from and date_to:
            key_expr += " AND GSI1SK BETWEEN :f AND :to"
            expr_vals[":f"] = {"S": date_from}
            expr_vals[":to"] = {"S": date_to}
        elif date_from:
            key_expr += " AND GSI1SK >= :f"
            expr_vals[":f"] = {"S": date_from}
        elif date_to:
            key_expr += " AND GSI1SK <= :to"
            expr_vals[":to"] = {"S": date_to}

        resp_items = ddb.query(
            TableName=TABLE,
            IndexName="GSI1",
            KeyConditionExpression=key_expr,
            ExpressionAttributeValues=expr_vals,
            ScanIndexForward=False,
            Limit=100,
        )
    else:
        # Query by userId
        key_expr = "PK = :u"
        expr_vals = {":u": {"S": user_id}}
        resp_items = ddb.query(
            TableName=TABLE,
            KeyConditionExpression=key_expr,
            ExpressionAttributeValues=expr_vals,
            ScanIndexForward=False,
            Limit=100,
        )

    items = []
    for it in resp_items.get("Items", []):
        items.append({
            "userId": it["userId"]["S"],
            "imageId": it["imageId"]["S"],
            "title": it.get("title", {}).get("S", ""),
            "tags": list(it.get("tags", {}).get("SS", [])),
            "contentType": it["contentType"]["S"],
            "createdAt": it["createdAt"]["S"],
        })
    return resp(200, {"items": items})
