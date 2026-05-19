# EMS Deployment Guide
### From GitHub Push to CloudFront — Step by Step

---

## Prerequisites

Before you begin, make sure you have the following installed and configured locally:

- **Git** — for source control
- **Python 3.11** — for backend packaging
- **Node.js + npm** — for frontend builds
- **AWS CLI** — authenticated with `aws configure`
- **Terraform** — for infrastructure provisioning
- An **AWS account** with permissions to create Lambda, S3, CloudFront, API Gateway, EC2, and IAM resources
- A **GitHub repository** for the EMS project

---

## AWS CLI Setup and Resource Querying

### Install the AWS CLI

**macOS (Homebrew):**
```bash
brew install awscli
```

**Windows:**
Download and run the MSI installer from https://aws.amazon.com/cli/

**Linux:**
```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
```

Verify installation:
```bash
aws --version
```

### Configure AWS CLI credentials

```bash
aws configure
```

You will be prompted for:
```
AWS Access Key ID:      <your IAM user access key>
AWS Secret Access Key:  <your IAM user secret key>
Default region name:    us-east-1
Default output format:  json
```

Verify your identity:
```bash
aws sts get-caller-identity
```

### Useful AWS CLI Query Commands

**List all Lambda functions:**
```bash
aws lambda list-functions --query 'Functions[*].[FunctionName,Runtime,LastModified]' --output table
```

**Get Lambda function configuration:**
```bash
aws lambda get-function-configuration --function-name ems-backend-prod
```

**Tail Lambda logs in real time:**
```bash
aws logs tail /aws/lambda/ems-backend-prod --follow
```

**List all S3 buckets:**
```bash
aws s3 ls
```

**List contents of the frontend S3 bucket:**
```bash
aws s3 ls s3://ems-frontend-prod-xyz/
```

**List all CloudFront distributions:**
```bash
aws cloudfront list-distributions \
  --query 'DistributionList.Items[*].[Id,DomainName,Status]' \
  --output table
```

**Get a specific CloudFront distribution:**
```bash
aws cloudfront get-distribution --id YOUR_DISTRIBUTION_ID
```

**List API Gateway APIs:**
```bash
aws apigatewayv2 list-apis --query 'Items[*].[Name,ApiId,ApiEndpoint]' --output table
```

**List EC2 instances:**
```bash
aws ec2 describe-instances \
  --query 'Reservations[*].Instances[*].[InstanceId,State.Name,PrivateIpAddress,Tags[?Key==`Name`].Value|[0]]' \
  --output table
```

**Get EC2 instance status:**
```bash
aws ec2 describe-instance-status --instance-ids i-0abc123def456
```

**List IAM roles:**
```bash
aws iam list-roles --query 'Roles[*].[RoleName,CreateDate]' --output table
```

**Check which policies are attached to the Lambda role:**
```bash
aws iam list-attached-role-policies --role-name ems-lambda-role
```

---

## Phase 1 — Push Code to GitHub

### Step 1: Prepare your .gitignore

Before committing, make sure the following are excluded:

```
backend/venv/
backend/.env
frontend/node_modules/
frontend/dist/
*.pyc
__pycache__/
.terraform/
terraform.tfstate
terraform.tfstate.backup
.DS_Store
```

### Step 2: Stage and commit your code

```bash
git add backend/ frontend/ terraform/ Makefile README.md .gitignore
git commit -m "feat: initial EMS fullstack application"
```

Use the conventional commit format for all future commits:
- `feat(auth): add JWT refresh logic`
- `fix(employees): correct ID validation pattern`
- `docs: update deployment guide`

### Step 3: Push to your feature branch

```bash
git checkout -b feature/your-feature-name
git push origin feature/your-feature-name
```

### Step 4: Open a Pull Request on GitHub

- Navigate to your GitHub repository
- Open a Pull Request from your feature branch → `develop`
- Add a description of changes
- Wait for CI checks to pass (GitHub Actions runs pytest + npm test automatically)
- Get a code review approval, then merge

### Step 5: Promote to main for production

```bash
git checkout main
git pull origin main
git merge develop

git tag -a v1.0.0 -m "Release v1.0.0"
git push origin main --tags
```

---

## Phase 2 — Provision AWS Infrastructure with Terraform

Terraform creates all the AWS resources needed: EC2 (MongoDB), Lambda (backend), API Gateway, S3, CloudFront, and IAM roles.

### Step 6: Initialize Terraform

```bash
cd terraform/
terraform init
```

This downloads the required providers and sets up the state backend.

### Step 7: Review the plan

```bash
terraform plan
```

Read through the output carefully. You should see resources being created for:
- EC2 instance (MongoDB)
- Security group allowing port 27017 from Lambda
- Lambda function (Python 3.11 runtime, backend code deployed as a ZIP)
- API Gateway (HTTP API with Lambda integration)
- S3 bucket (static website hosting for frontend)
- CloudFront distribution (pointing to S3 origin)
- IAM role for Lambda

### Step 8: Apply the infrastructure

```bash
terraform apply
```

Type `yes` when prompted. This will take 5–10 minutes. When complete, Terraform outputs the key values you need:

```
api_gateway_url   = "https://abc123.execute-api.us-east-1.amazonaws.com/prod"
cloudfront_domain = "d1abc123xyz.cloudfront.net"
s3_bucket_name    = "ems-frontend-prod-xyz"
ec2_instance_ip   = "10.0.1.50"
```

**Save these outputs** — you will need them in the next steps.

---

## Phase 3 — Update CORS with the Real CloudFront URL

Now that you have the actual CloudFront domain, update the CORS configuration in the backend before deploying.

### Step 9: Update CORS in the backend code

In `backend/app/core/settings.py`, add an `ALLOWED_ORIGINS` setting:

```python
ALLOWED_ORIGINS: str = "http://localhost:5173"
```

In `backend/app/main.py`, replace the hardcoded origin list:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)
```

In `backend/.env` (for production packaging — do NOT commit this file):

```
ALLOWED_ORIGINS=https://d1abc123xyz.cloudfront.net
APP_ENV=production
MONGO_URL=mongodb://ems_user:YOUR_PASSWORD@<EC2_PRIVATE_IP>:27017/ems_db
MONGO_DB_NAME=ems_db
JWT_SECRET_KEY=your-very-long-random-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Commit the code changes (not the .env file):

```bash
git add backend/app/core/settings.py backend/app/main.py
git commit -m "feat(cors): read allowed origins from settings for production"
git push origin main
```

---

## Phase 4 — Package and Deploy the Backend (Lambda)

### Step 10: Install dependencies into a package directory

```bash
cd backend/

pip install \
  -r requirements.txt \
  --platform manylinux2014_x86_64 \
  --target ./package \
  --only-binary=:all: \
  --python-version 3.11
```

> The `--platform` and `--only-binary` flags ensure native packages like `bcrypt` are compiled for Linux, not your local OS.

### Step 11: Add Mangum to requirements.txt

FastAPI is an ASGI app. Lambda needs a wrapper to call it. Add Mangum:

```
mangum==0.17.0
```

Then add this to the bottom of `backend/app/main.py`:

```python
from mangum import Mangum
handler = Mangum(app)
```

### Step 12: Bundle the application code

```bash
cp -r app/ package/
cp .env package/   # include the production .env

cd package/
zip -r ../lambda_deployment.zip .
cd ..
```

### Step 13: Upload the ZIP to Lambda

```bash
aws lambda update-function-code \
  --function-name ems-backend-prod \
  --zip-file fileb://lambda_deployment.zip
```

Wait for the update to complete:

```bash
aws lambda wait function-updated --function-name ems-backend-prod
```

### Step 14: Verify the Lambda is running correctly

```bash
aws lambda invoke \
  --function-name ems-backend-prod \
  --payload '{"httpMethod":"GET","path":"/health","headers":{},"queryStringParameters":null,"body":null}' \
  response.json

cat response.json
```

---

## Phase 5 — Build and Deploy the Frontend (S3)

### Step 15: Set the production API URL

Create `frontend/.env.production` (do NOT commit this):

```
VITE_API_URL=https://abc123.execute-api.us-east-1.amazonaws.com/prod
```

Update `frontend/src/api/axios.ts` to read from the env variable:

```typescript
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
})
```

### Step 16: Build the frontend

```bash
cd frontend/
npm install
npm run build
```

This produces the production bundle in `frontend/dist/`.

### Step 17: Upload the build to S3

```bash
aws s3 sync dist/ s3://ems-frontend-prod-xyz/ \
  --delete \
  --cache-control "public, max-age=31536000, immutable"

# index.html gets a shorter cache so new deploys are picked up immediately
aws s3 cp dist/index.html s3://ems-frontend-prod-xyz/index.html \
  --cache-control "no-cache, no-store, must-revalidate" \
  --content-type "text/html"
```

---

## Phase 6 — Invalidate CloudFront Cache

### Step 18: Create a CloudFront invalidation

```bash
aws cloudfront create-invalidation \
  --distribution-id YOUR_DISTRIBUTION_ID \
  --paths "/*"
```

Invalidation typically completes within 1–3 minutes. Check status:

```bash
aws cloudfront get-invalidation \
  --distribution-id YOUR_DISTRIBUTION_ID \
  --id INVALIDATION_ID
```

---

## Phase 7 — Verify End-to-End

### Step 19: Check the backend health endpoint

```bash
curl https://abc123.execute-api.us-east-1.amazonaws.com/prod/health
```

Expected: `{"status": "ok"}`

### Step 20: Open the CloudFront URL in a browser

Navigate to:
```
https://d1abc123xyz.cloudfront.net
```

You should be redirected to `/login`. Register a user, log in, and verify the dashboard loads and API calls succeed in the browser Network tab.

### Step 21: Check Lambda logs if anything is wrong

```bash
aws logs tail /aws/lambda/ems-backend-prod --follow
```

Common issues:
- **CORS errors** → check `ALLOWED_ORIGINS` in your `.env` matches the CloudFront domain exactly
- **502 Bad Gateway** → Lambda import error; check logs for missing packages or wrong handler path (`app.main.handler`)
- **MongoDB timeout** → verify EC2 security group allows port 27017 from the Lambda's security group

---

## CI/CD via GitHub Actions (Ongoing Deploys)

Once the infrastructure is in place, subsequent deploys are handled automatically on push to `main`.

GitHub Secrets to configure in your repo settings:

| Secret Name | Value |
|---|---|
| `AWS_ACCESS_KEY_ID` | IAM user access key |
| `AWS_SECRET_ACCESS_KEY` | IAM user secret key |
| `AWS_REGION` | e.g. `us-east-1` |
| `LAMBDA_FUNCTION_NAME` | `ems-backend-prod` |
| `S3_BUCKET_NAME` | `ems-frontend-prod-xyz` |
| `CLOUDFRONT_DISTRIBUTION_ID` | From Terraform output |
| `VITE_API_URL` | API Gateway URL |
| `MONGO_URL` | MongoDB connection string |
| `JWT_SECRET_KEY` | JWT signing secret |
| `ALLOWED_ORIGINS` | CloudFront URL |

---

## Summary: Deployment Flow at a Glance

```
Local code changes
       │
       ▼
  git push → GitHub (feature branch)
       │
       ▼
  Pull Request → CI runs tests (pytest + npm test)
       │
       ▼
  Merge to main → CD pipeline triggers
       │
       ├──► Package backend → upload to Lambda
       │
       ├──► npm run build → sync dist/ to S3
       │
       └──► CloudFront invalidation
                   │
                   ▼
      https://d1abc123xyz.cloudfront.net  ✓
```

---

## Quick Reference

| Resource | Command / URL |
|---|---|
| Frontend | `https://YOUR_CF_DOMAIN.cloudfront.net` |
| Backend API | `https://YOUR_APIGW_ID.execute-api.REGION.amazonaws.com/prod` |
| Swagger Docs | `<API Gateway URL>/docs` |
| Health Check | `<API Gateway URL>/health` |
| Lambda logs | `aws logs tail /aws/lambda/ems-backend-prod --follow` |
| Redeploy backend | `aws lambda update-function-code --function-name ems-backend-prod --zip-file fileb://lambda_deployment.zip` |
| Redeploy frontend | `aws s3 sync dist/ s3://BUCKET_NAME/ --delete` |
| Invalidate CDN | `aws cloudfront create-invalidation --distribution-id ID --paths "/*"` |

---

## Terraform File Contents

The following files belong in your `terraform/` directory. Create each one as shown.

---

### `terraform/main.tf`

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  required_version = ">= 1.5.0"
}

provider "aws" {
  region = var.aws_region
}

# ─────────────────────────────────────────
# EC2 — MongoDB
# ─────────────────────────────────────────
resource "aws_instance" "mongodb" {
  ami                    = var.mongodb_ami
  instance_type          = "t3.small"
  key_name               = var.key_pair_name
  vpc_security_group_ids = [aws_security_group.mongodb_sg.id]
  subnet_id              = var.subnet_id

  user_data = <<-EOF
    #!/bin/bash
    apt-get update -y
    apt-get install -y gnupg curl
    curl -fsSL https://www.mongodb.org/static/pgp/server-7.0.asc | gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor
    echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | tee /etc/apt/sources.list.d/mongodb-org-7.0.list
    apt-get update -y
    apt-get install -y mongodb-org
    systemctl start mongod
    systemctl enable mongod
    mongosh --eval "
      use ems_db;
      db.createUser({
        user: '${var.mongo_username}',
        pwd: '${var.mongo_password}',
        roles: [{ role: 'readWrite', db: 'ems_db' }]
      });
    "
  EOF

  tags = {
    Name        = "ems-mongodb"
    Environment = var.environment
  }
}

resource "aws_security_group" "mongodb_sg" {
  name        = "ems-mongodb-sg"
  description = "Allow MongoDB access from Lambda"
  vpc_id      = var.vpc_id

  ingress {
    from_port       = 27017
    to_port         = 27017
    protocol        = "tcp"
    security_groups = [aws_security_group.lambda_sg.id]
    description     = "MongoDB from Lambda"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "ems-mongodb-sg" }
}

# ─────────────────────────────────────────
# Lambda — FastAPI Backend
# ─────────────────────────────────────────
resource "aws_security_group" "lambda_sg" {
  name        = "ems-lambda-sg"
  description = "Lambda outbound to MongoDB and internet"
  vpc_id      = var.vpc_id

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "ems-lambda-sg" }
}

resource "aws_iam_role" "lambda_role" {
  name = "ems-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "lambda_basic" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

resource "aws_lambda_function" "backend" {
  function_name = "ems-backend-prod"
  role          = aws_iam_role.lambda_role.arn
  handler       = "app.main.handler"
  runtime       = "python3.11"
  timeout       = 30
  memory_size   = 512

  filename         = "${path.module}/../backend/lambda_deployment.zip"
  source_code_hash = filebase64sha256("${path.module}/../backend/lambda_deployment.zip")

  vpc_config {
    subnet_ids         = [var.subnet_id]
    security_group_ids = [aws_security_group.lambda_sg.id]
  }

  environment {
    variables = {
      APP_ENV                         = var.environment
      MONGO_URL                       = "mongodb://${var.mongo_username}:${var.mongo_password}@${aws_instance.mongodb.private_ip}:27017/ems_db"
      MONGO_DB_NAME                   = "ems_db"
      JWT_SECRET_KEY                  = var.jwt_secret_key
      JWT_ALGORITHM                   = "HS256"
      JWT_ACCESS_TOKEN_EXPIRE_MINUTES = "30"
      ALLOWED_ORIGINS                 = "https://${aws_cloudfront_distribution.frontend.domain_name}"
    }
  }

  depends_on = [aws_instance.mongodb]

  tags = { Environment = var.environment }
}

# ─────────────────────────────────────────
# API Gateway — HTTP API
# ─────────────────────────────────────────
resource "aws_apigatewayv2_api" "api" {
  name          = "ems-api"
  protocol_type = "HTTP"

  cors_configuration {
    allow_origins = ["https://${aws_cloudfront_distribution.frontend.domain_name}"]
    allow_methods = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    allow_headers = ["Content-Type", "Authorization"]
    max_age       = 300
  }
}

resource "aws_apigatewayv2_integration" "lambda" {
  api_id                 = aws_apigatewayv2_api.api.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.backend.invoke_arn
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "proxy" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "$default"
  target    = "integrations/${aws_apigatewayv2_integration.lambda.id}"
}

resource "aws_apigatewayv2_stage" "prod" {
  api_id      = aws_apigatewayv2_api.api.id
  name        = "prod"
  auto_deploy = true
}

resource "aws_lambda_permission" "apigw" {
  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.backend.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.api.execution_arn}/*/*"
}

# ─────────────────────────────────────────
# S3 — Frontend Static Hosting
# ─────────────────────────────────────────
resource "aws_s3_bucket" "frontend" {
  bucket        = "ems-frontend-${var.environment}-${random_id.suffix.hex}"
  force_destroy = true
  tags          = { Environment = var.environment }
}

resource "random_id" "suffix" {
  byte_length = 4
}

resource "aws_s3_bucket_public_access_block" "frontend" {
  bucket                  = aws_s3_bucket.frontend.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_policy" "frontend" {
  bucket = aws_s3_bucket.frontend.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "cloudfront.amazonaws.com" }
      Action    = "s3:GetObject"
      Resource  = "${aws_s3_bucket.frontend.arn}/*"
      Condition = {
        StringEquals = {
          "AWS:SourceArn" = aws_cloudfront_distribution.frontend.arn
        }
      }
    }]
  })

  depends_on = [aws_cloudfront_distribution.frontend]
}

# ─────────────────────────────────────────
# CloudFront — CDN
# ─────────────────────────────────────────
resource "aws_cloudfront_origin_access_control" "frontend" {
  name                              = "ems-oac"
  origin_access_control_origin_type = "s3"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

resource "aws_cloudfront_distribution" "frontend" {
  enabled             = true
  default_root_object = "index.html"
  price_class         = "PriceClass_100"

  origin {
    domain_name              = aws_s3_bucket.frontend.bucket_regional_domain_name
    origin_id                = "s3-frontend"
    origin_access_control_id = aws_cloudfront_origin_access_control.frontend.id
  }

  default_cache_behavior {
    target_origin_id       = "s3-frontend"
    viewer_protocol_policy = "redirect-to-https"
    allowed_methods        = ["GET", "HEAD"]
    cached_methods         = ["GET", "HEAD"]

    forwarded_values {
      query_string = false
      cookies { forward = "none" }
    }

    min_ttl     = 0
    default_ttl = 86400
    max_ttl     = 31536000
  }

  # React Router — return index.html for all unmatched paths
  custom_error_response {
    error_code         = 403
    response_code      = 200
    response_page_path = "/index.html"
  }

  custom_error_response {
    error_code         = 404
    response_code      = 200
    response_page_path = "/index.html"
  }

  restrictions {
    geo_restriction { restriction_type = "none" }
  }

  viewer_certificate {
    cloudfront_default_certificate = true
  }

  tags = { Environment = var.environment }
}
```

---

### `terraform/variables.tf`

```hcl
variable "aws_region" {
  description = "AWS region to deploy resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment (prod, staging)"
  type        = string
  default     = "prod"
}

variable "vpc_id" {
  description = "VPC ID where Lambda and EC2 will be deployed"
  type        = string
}

variable "subnet_id" {
  description = "Subnet ID for Lambda and EC2 (must be in same VPC)"
  type        = string
}

variable "mongodb_ami" {
  description = "AMI ID for the MongoDB EC2 instance (Ubuntu 22.04 recommended)"
  type        = string
  default     = "ami-0c7217cdde317cfec"  # Ubuntu 22.04 us-east-1
}

variable "key_pair_name" {
  description = "EC2 key pair name for SSH access to the MongoDB instance"
  type        = string
}

variable "mongo_username" {
  description = "MongoDB application username"
  type        = string
  default     = "ems_user"
  sensitive   = true
}

variable "mongo_password" {
  description = "MongoDB application password"
  type        = string
  sensitive   = true
}

variable "jwt_secret_key" {
  description = "Secret key for signing JWT tokens"
  type        = string
  sensitive   = true
}
```

---

### `terraform/outputs.tf`

```hcl
output "cloudfront_domain" {
  description = "CloudFront distribution domain — this is your frontend URL"
  value       = "https://${aws_cloudfront_distribution.frontend.domain_name}"
}

output "api_gateway_url" {
  description = "API Gateway invoke URL — this is your backend base URL"
  value       = aws_apigatewayv2_stage.prod.invoke_url
}

output "s3_bucket_name" {
  description = "S3 bucket name for the frontend build files"
  value       = aws_s3_bucket.frontend.bucket
}

output "ec2_instance_id" {
  description = "EC2 instance ID for the MongoDB server"
  value       = aws_instance.mongodb.id
}

output "ec2_private_ip" {
  description = "Private IP of the MongoDB EC2 instance"
  value       = aws_instance.mongodb.private_ip
}

output "lambda_function_name" {
  description = "Lambda function name for the backend"
  value       = aws_lambda_function.backend.function_name
}

output "cloudfront_distribution_id" {
  description = "CloudFront distribution ID — used for cache invalidation"
  value       = aws_cloudfront_distribution.frontend.id
}
```

---

### `terraform/terraform.tfvars` — DO NOT COMMIT (add to .gitignore)

```hcl
aws_region     = "us-east-1"
environment    = "prod"
vpc_id         = "vpc-0abc123"
subnet_id      = "subnet-0abc123"
key_pair_name  = "your-ec2-keypair"
mongo_username = "ems_user"
mongo_password = "YourStrongPasswordHere"
jwt_secret_key = "your-very-long-random-jwt-secret"
```
