# lambda-tells-us-hello-world

A minimal serverless "Hello World" API on AWS: a Python AWS Lambda function behind an Amazon API Gateway REST endpoint, provisioned with Terraform.

A `GET` request returns `Hello World`. Pass an optional `name` query parameter to greet someone: `?name=Lars` returns `Hello World, Lars`.

## Features

- Python 3 Lambda handler with CORS enabled (`Access-Control-Allow-Origin: *`)
- Optional `name` query parameter: surrounding whitespace is trimmed, blank values fall back to the plain greeting, and the value is truncated to 100 characters
- Handler errors are logged and answered with HTTP `500` and a generic body
- Unit tests for the handler using only the Python standard library (`unittest`, no dependencies)
- Infrastructure as code: API Gateway, IAM role, Lambda and deployment are created by Terraform
- Configurable region, names and stage through Terraform variables (`variables.tf`), all with defaults
- Shell scripts to build the Lambda package, deploy the stack and tear it down again
- GitHub Actions CI (Python tests, ShellCheck, Lambda package build, `terraform fmt` and `terraform validate`) and Dependabot updates for GitHub Actions

## Tech stack

- **AWS Lambda** (Python runtime) for the handler
- **Amazon API Gateway** (REST API) as the public HTTP entry point, stage `prod`
- **Terraform** (AWS provider, region `eu-central-1`) for provisioning
- **Bash** and `zip` for packaging and deployment helpers

The API Gateway, IAM, Lambda and deployment building blocks are Terraform modules from the GitHub repository [`larswillrich/api-gateway-with-lambda-and-dynamodb`](https://github.com/larswillrich/api-gateway-with-lambda-and-dynamodb), referenced in `main.tf`.

## Project structure

```
.
├── helloworld.py        # Lambda handler (the function that runs on AWS)
├── test_helloworld.py   # Unit tests for the handler
├── buildLambda.sh       # Packages helloworld.py into helloworld/helloworld.zip
├── main.tf              # Terraform modules: API Gateway, IAM, Lambda, deployment
├── variables.tf         # Terraform input variables (region, names, stage) with defaults
├── output.tf            # Terraform outputs (API id, Lambda name/ARN, invoke URL, ...)
├── provider.tf          # Terraform version constraint, AWS provider
├── apply.sh             # terraform init + apply, module by module
├── destroy.sh           # terraform destroy, module by module (reverse order)
├── .github/
│   ├── workflows/ci.yml     # CI pipeline (tests, lint, build, Terraform checks)
│   └── dependabot.yml       # Weekly update check for GitHub Actions
└── .gitignore
```

## Prerequisites

- An AWS account and credentials configured for the AWS CLI or environment variables (for example `AWS_PROFILE`), with permission to create API Gateway, IAM and Lambda resources
- [Terraform](https://developer.hashicorp.com/terraform/install) 1.5 or newer (CI uses 1.9.8); `terraform init` installs the AWS provider `~> 5.0`
- Python 3 (to run the handler and the unit tests locally)
- `zip` (available by default on macOS and most Linux distributions)
- Optional for local checks: [ShellCheck](https://www.shellcheck.net/) for the shell scripts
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

## Tests

The unit tests cover the message building (missing, blank, trimmed and truncated names), the success response and the `500` error path. They run with the standard library only, from the repository root:

```bash
python3 -m unittest -v
```

## Continuous integration

`.github/workflows/ci.yml` runs on every push to `master` and on every pull request, in three independent jobs:

| Job | What it does |
| --- | --- |
| `python` | Byte-compiles `helloworld.py` and runs the unit tests on Python 3.12 |
| `shell` | Lints `buildLambda.sh`, `apply.sh` and `destroy.sh` with ShellCheck, builds the Lambda package and checks that it contains `helloworld.py` |
| `terraform` | Checks formatting (`terraform fmt -check -recursive`), runs `terraform init -backend=false` and `terraform validate` |

The CI never applies Terraform and never talks to AWS. Dependabot proposes weekly updates for the GitHub Actions versions used in the workflow.

## Configuration

The Terraform settings are defined as variables in `variables.tf`. Override them with `-var`, a `*.tfvars` file or `TF_VAR_*` environment variables, for example:

```bash
terraform apply -var="aws_region=eu-west-1" -var="stage_name=dev"
```

| Variable | Default | Description |
| --- | --- | --- |
| `aws_region` | `eu-central-1` | AWS region for all resources |
| `api_name` | `hello` | Name of the API Gateway REST API |
| `api_gateway_name` | `helloworld_api` | Name of the API Gateway resource |
| `function_name` | `helloworld` | Name of the Lambda function |
| `stage_name` | `prod` | API Gateway deployment stage (part of the invoke URL) |

The maximum length of `name` is set in `helloworld.py` (`MAX_NAME_LENGTH`, currently `100`).

`apply.sh` and `destroy.sh` do not forward command-line arguments, so `-var` flags only work with `terraform` commands you run yourself. `TF_VAR_*` environment variables apply to the scripts as well, for example `TF_VAR_stage_name=dev ./apply.sh`.

No secrets are stored in this repository. AWS credentials must come from your local AWS configuration.

## Notes and limitations

- Terraform state (`*.tfstate`) is git-ignored and stored locally by default. For shared use, configure a remote backend.
- The Terraform modules are pinned to commit `3a1dfd9` of the upstream repository (`?ref=` in `main.tf`). Upstream changes only take effect after the ref is updated deliberately; the upstream module interface (inputs and outputs) must be checked when bumping it.
- `apply.sh` and `destroy.sh` target modules individually. Run `terraform apply` without `--target` if you change the module structure.
- The CI `terraform` job downloads the modules from GitHub, so it depends on network access and on the upstream repository being available.
- The AWS provider is constrained to `~> 5.0` in `provider.tf`, because the pinned upstream modules use arguments that the AWS provider 6.x removed.

## License

No license file is included. All rights are reserved by the author unless a license is added.
