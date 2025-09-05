#!/usr/bin/env bash
set -euo pipefail
ENDPOINT=http://localhost:4566
aws --endpoint-url=$ENDPOINT cloudformation delete-stack --stack-name image-api || true
