import json, base64, boto3
from moto import mock_aws
from src.handlers.upload_image import handler

@mock_aws
def test_upload_image_ok(monkeypatch):
    # Setup fake AWS
    s3 = boto3.client("s3", region_name="us-east-1")
    ddb = boto3.client("dynamodb", region_name="us-east-1")
    s3.create_bucket(Bucket="images-bucket")
    ddb.create_table(
        TableName="ImagesTable",
        BillingMode="PAY_PER_REQUEST",
        AttributeDefinitions=[
            {"AttributeName":"PK","AttributeType":"S"},
            {"AttributeName":"SK","AttributeType":"S"},
            {"AttributeName":"GSI1PK","AttributeType":"S"},
            {"AttributeName":"GSI1SK","AttributeType":"S"},
        ],
        KeySchema=[
            {"AttributeName":"PK","KeyType":"HASH"},
            {"AttributeName":"SK","KeyType":"RANGE"},
        ],
        GlobalSecondaryIndexes=[{
            "IndexName":"GSI1",
            "KeySchema":[
                {"AttributeName":"GSI1PK","KeyType":"HASH"},
                {"AttributeName":"GSI1SK","KeyType":"RANGE"},
            ],
            "Projection":{"ProjectionType":"ALL"},
        }]
    )
    img_bytes = b"hello"
    payload = {
        "userId":"u1",
        "contentType":"image/png",
        "imageBase64": base64.b64encode(img_bytes).decode(),
        "metadata":{"title":"t","tags":["x","y"]}
    }
    event = {"body": json.dumps(payload)}
    res = handler(event, None)
    assert res["statusCode"] == 201
