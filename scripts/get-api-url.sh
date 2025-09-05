#!/usr/bin/env bash
set -euo pipefail
ENDPOINT=http://localhost:4566
API_ID=$(aws --endpoint-url=$ENDPOINT apigateway get-rest-apis --query 'items[?name==`ImageServiceApi`].id' --output text)
echo "http://${API_ID}.execute-api.localhost.localstack.cloud:4566/prod"
