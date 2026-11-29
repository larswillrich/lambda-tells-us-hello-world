# Modules come from larswillrich/api-gateway-with-lambda-and-dynamodb, pinned to a
# commit so that upstream changes cannot break this configuration unnoticed.
# Bump the ref deliberately after checking the upstream interface.
module "api_gateway" {
  source           = "github.com/larswillrich/api-gateway-with-lambda-and-dynamodb.git//modules/apigateway?ref=3a1dfd9167d9a6bf2b8a2fed8d902268d4e54a5e"
  api_name         = var.api_name
  api_gateway_name = var.api_gateway_name
}

module "api_gateway_get_method" {
  source            = "github.com/larswillrich/api-gateway-with-lambda-and-dynamodb.git//modules/apiMethod?ref=3a1dfd9167d9a6bf2b8a2fed8d902268d4e54a5e"
  http_method       = "GET"
  rest_api_id       = module.api_gateway.rest_api_id
  resource_id       = module.api_gateway.resource_id
  resource_path     = module.api_gateway.resource_path
  lambda_invoke_arn = module.lambda_hello_world.lambda_invoke_arn
  function_name     = module.lambda_hello_world.function_name
}

module "basic_infrastructure" {
  source = "github.com/larswillrich/api-gateway-with-lambda-and-dynamodb.git//modules/basicInfrastructure?ref=3a1dfd9167d9a6bf2b8a2fed8d902268d4e54a5e"
}

module "lambda_hello_world" {
  source        = "github.com/larswillrich/api-gateway-with-lambda-and-dynamodb.git//modules/lambda?ref=3a1dfd9167d9a6bf2b8a2fed8d902268d4e54a5e"
  function_name = var.function_name
  iam_role_arn  = module.basic_infrastructure.iam_role_arn
}

module "api_gateway_deployment" {
  source      = "github.com/larswillrich/api-gateway-with-lambda-and-dynamodb.git//modules/deployAPIGateway?ref=3a1dfd9167d9a6bf2b8a2fed8d902268d4e54a5e"
  stage_name  = var.stage_name
  rest_api_id = module.api_gateway.rest_api_id

  # Creates a new deployment whenever the method or its Lambda integration changes.
  redeploy_fingerprints = [
    module.api_gateway_get_method.deployment_fingerprint,
  ]
}
