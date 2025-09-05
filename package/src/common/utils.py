from __future__ import annotations
import base64, json, os, uuid, datetime, boto3
from typing import Any, Dict


def now_iso() -> str:
    return datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"

def new_id() -> str:
    return str(uuid.uuid4())

def resp(status: int, body: Dict[str, Any] | list | str):
    if not isinstance(body, str):
        body = json.dumps(body)
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": body,
    }

def require_env(name: str) -> str:
    v = os.getenv(name)
    if not v:
        raise RuntimeError(f"Missing env var: {name}")
    return v

def decode_base64(b64: str) -> bytes:
    return base64.b64decode(b64)

def get_client(service: str):
    """Return boto3 client patched for moto (no endpoint_url) or LocalStack (with endpoint_url)."""
    endpoint = os.getenv("AWS_ENDPOINT_URL")
    if endpoint:
        return boto3.client(service, endpoint_url=endpoint)
    return boto3.client(service, region_name="us-east-1")
