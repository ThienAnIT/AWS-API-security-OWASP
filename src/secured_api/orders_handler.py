import json
import os
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource("dynamodb")
owasp-orders_table = dynamodb.Table(os.environ.get("owasp-orders_TABLE", "owasp-orders"))

def lambda_handler(event, context):
    # Lấy userId đã xác thực từ Lambda Authorizer
    auth_context = event.get("requestContext", {}).get("authorizer", {})
    token_user_id = auth_context.get("userId")
    token_role = auth_context.get("role", "user")

    path_user_id = (event.get("pathParameters") or {}).get("userId")

    if not token_user_id:
        return {"statusCode": 401, "body": json.dumps({"error": "Unauthorized"})}

    # Chặn BOLA: chỉ chính chủ (hoặc admin) mới được xem đơn hàng
    if token_user_id != path_user_id and token_role != "admin":
        return {
            "statusCode": 403,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Forbidden: You cannot access another user's owasp-orders"})
        }

    resp = owasp-orders_table.scan(
        FilterExpression=Key("userId").eq(path_user_id)
    )
    items = resp.get("Items", [])
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"userId": path_user_id, "owasp-orders": items}, default=str)
    }