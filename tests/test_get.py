import json, base64, boto3
from moto import mock_aws
from src.handlers.upload_image import handler as upload
from src.handlers.get_image import handler as get_handler

@mock_aws
def test_get_url():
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
    img = base64.b64encode(b"hello").decode()
    payload = {"userId":"u1","contentType":"image/png","imageBase64":img,"metadata":{"tags":["x"]}}
    up = upload({"body": json.dumps(payload)}, None)
    image_id = json.loads(up["body"])["imageId"]
    res = get_handler({"pathParameters":{"imageId": image_id},"queryStringParameters":{"userId":"u1"}}, None)
    assert res["statusCode"] == 200
    assert "downloadUrl" in json.loads(res["body"])
