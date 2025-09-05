# #!/usr/bin/env bash
# set -euo pipefail

# STACK=image-api
# PKG_BUCKET=cf-packages
# REGION=us-east-1
# ENDPOINT=http://localhost:4566

# # Create packaging bucket (works in LocalStack)
# aws --endpoint-url=$ENDPOINT s3 mb s3://$PKG_BUCKET || true

# # Zip Lambda code
# rm -f lambda.zip
# zip -r lambda.zip src > /dev/null

# # Upload artifact
# aws --endpoint-url=$ENDPOINT s3 cp lambda.zip s3://$PKG_BUCKET/lambda.zip

# # Deploy CloudFormation stack
# aws --endpoint-url=$ENDPOINT cloudformation deploy \
#   --stack-name $STACK \
#   --template-file template.yaml \
#   --capabilities CAPABILITY_NAMED_IAM

# # Update Lambda code from S3
# for FN in upload-image list-images get-image delete-image; do
#   aws --endpoint-url=$ENDPOINT lambda update-function-code \
#     --function-name $FN \
#     --s3-bucket $PKG_BUCKET \
#     --s3-key lambda.zip >/dev/null
# done

# # Output API URL
# ./scripts/get-api-url.sh



#!/usr/bin/env bash
set -euo pipefail

STACK=image-api
PKG_BUCKET=cf-packages
REGION=us-east-1
ENDPOINT=http://localhost:4566

# Create bucket
aws --endpoint-url=$ENDPOINT s3 mb s3://$PKG_BUCKET || true

# Clean old package
rm -rf package lambda.zip

# Install deps locally into ./package
pip install --target ./package -r requirements.txt

# Copy src code into package
cp -r src ./package/

# Zip everything
cd package
zip -r ../lambda.zip . > /dev/null
cd ..

# Upload artifact
aws --endpoint-url=$ENDPOINT s3 cp lambda.zip s3://$PKG_BUCKET/lambda.zip

# Deploy stack
aws --endpoint-url=$ENDPOINT cloudformation deploy \
  --stack-name $STACK \
  --template-file template.yaml \
  --capabilities CAPABILITY_NAMED_IAM

# Update Lambda code
for FN in upload-image list-images get-image delete-image; do
  aws --endpoint-url=$ENDPOINT lambda update-function-code \
    --function-name $FN \
    --s3-bucket $PKG_BUCKET \
    --s3-key lambda.zip >/dev/null
done

# Output API URL
./scripts/get-api-url.sh
