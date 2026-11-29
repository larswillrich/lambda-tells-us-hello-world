"""AWS Lambda handler behind an API Gateway GET endpoint.

Responds with "Hello World". If the query string contains `name`, the
(truncated) value is appended: "Hello World, <name>".
"""
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

GREETING = "Hello World"
MAX_NAME_LENGTH = 100
CORS_HEADERS = {"Access-Control-Allow-Origin": "*"}


def _build_message(event):
    params = event.get("multiValueQueryStringParameters") or {}
    values = params.get("name")
    if not values:
        return GREETING
    return "{}, {}".format(GREETING, values[0][:MAX_NAME_LENGTH])


def handle(event, context):
    logger.info("Hello request received")
    try:
        body = _build_message(event)
        return {"statusCode": 200, "headers": dict(CORS_HEADERS), "body": body}
    except Exception:
        logger.exception("Could not build response")
        return {"statusCode": 500, "headers": dict(CORS_HEADERS), "body": "error"}
