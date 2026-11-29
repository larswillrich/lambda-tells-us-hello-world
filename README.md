# lambda-tells-us-hello-world

A minimal serverless "Hello World" API on AWS: a Python AWS Lambda function behind an Amazon API Gateway REST endpoint, provisioned with Terraform.

A `GET` request returns `Hello World`. Pass an optional `name` query parameter to greet someone: `?name=Lars` returns `Hello World, Lars`.

## Features

- Python 3 Lambda handler with CORS enabled (`Access-Control-Allow-Origin: *`)
- Optional `name` query parameter, truncated to 100 characters
- Infrastructure as code: API Gateway, IAM role, Lambda and deployment are created by Terraform
- Shell scripts to build the Lambda package, deploy the stack and tear it down again

## Tech stack

- **AWS Lambda** (Python runtime) for the handler
- **Amazon API Gateway** (REST API) as the public HTTP entry point, stage `prod`
- **Terraform** (AWS provider, region `eu-central-1`) for provisioning
- **Bash** and `zip` for packaging and deployment helpers

The API Gateway, IAM, Lambda and deployment building blocks are Terraform modules from the GitHub repository [`larswillrich/api-gateway-with-lambda-and-dynamodb`](https://github.com/larswillrich/api-gateway-with-lambda-and-dynamodb), referenced in `main.tf`.

## Project structure

```
.
├── helloworld.py     # Lambda handler (the function that runs on AWS)
├── buildLambda.sh    # Packages helloworld.py into helloworld/helloworld.zip
├── main.tf           # Terraform modules: API Gateway, IAM, Lambda, deployment
├── output.tf         # Terraform outputs (API id, Lambda name/ARN, invoke URL, ...)
├── provider.tf       # AWS provider and region
├── apply.sh          # terraform init + apply, module by module
├── destroy.sh        # terraform destroy, module by module (reverse order)
└── .gitignore
```

## Prerequisites

- An AWS account and credentials configured for the AWS CLI or environment variables (for example `AWS_PROFILE`), with permission to create API Gateway, IAM and Lambda resources
- [Terraform](https://developer.hashicorp.com/terraform/install) (a version compatible with the AWS provider used by the modules)
- Python 3 (only needed to run the handler locally)
- `zip` (available by default on macOS and most Linux distributions)
- Network access to GitHub, because Terraform downloads the modules from it

## Setup and deployment

```bash
# 1. Build the Lambda package (creates helloworld/helloworld.zip)
./buildLambda.sh

# 2. Deploy everything (runs terraform init and apply)
./apply.sh

# 3. Read the invoke URL from the Terraform outputs
terraform output invoke_url
```

Then call the endpoint:

```bash
curl "$(terraform output -raw invoke_url)"
curl "$(terraform output -raw invoke_url)?name=Lars"
```

To remove all resources again:

```bash
./destroy.sh
```

## Running the handler locally

The handler has no third-party dependencies, so it can be imported and called directly:

```bash
python3 -c 'import helloworld; print(helloworld.handle({"multiValueQueryStringParameters": {"name": ["Lars"]}}, None))'
```

## Configuration

The stack is configured in code rather than through environment variables or a `.tfvars` file.

| Setting | Where | Current value |
| --- | --- | --- |
| AWS region | `provider.tf` | `eu-central-1` |
| Lambda function name | `main.tf` (`lambda_hello_world`) | `helloworld` |
| API name | `main.tf` (`api_gateway`) | `hello` |
| API Gateway stage | `main.tf` (`api_gateway_deployment`) | `prod` |
| Max. length of `name` | `helloworld.py` (`MAX_NAME_LENGTH`) | `100` |

No secrets are stored in this repository. AWS credentials must come from your local AWS configuration.

## Notes and limitations

- Terraform state (`*.tfstate`) is git-ignored and stored locally by default. For shared use, configure a remote backend.
- The Terraform modules are referenced without a pinned Git revision, so changes in the upstream repository affect the next `terraform init` or apply.
- `apply.sh` and `destroy.sh` target modules individually. Run `terraform apply` without `--target` if you change the module structure.

## License

No license file is included. All rights are reserved by the author unless a license is added.
