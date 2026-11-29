variable "aws_region" {
  description = "AWS region in which all resources are created."
  type        = string
  default     = "eu-central-1"
}

variable "api_name" {
  description = "Name of the API Gateway REST API (passed to the api_gateway module)."
  type        = string
  default     = "hello"
}

variable "api_gateway_name" {
  description = "Name of the API Gateway resource (passed to the api_gateway module)."
  type        = string
  default     = "helloworld_api"
}

variable "function_name" {
  description = "Name of the Lambda function."
  type        = string
  default     = "helloworld"
}

variable "stage_name" {
  description = "API Gateway deployment stage that exposes the invoke URL."
  type        = string
  default     = "prod"
}
