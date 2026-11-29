#!/usr/bin/env bash
# Destroys the stack module by module, in reverse dependency order.
set -euo pipefail

cd "$(dirname "$0")"

terraform destroy --target=module.api_gateway_deployment -auto-approve
terraform destroy --target=module.api_gateway_get_method -auto-approve
terraform destroy --target=module.lambda_hello_world -auto-approve
terraform destroy --target=module.basic_infrastructure -auto-approve
terraform destroy --target=module.api_gateway -auto-approve
