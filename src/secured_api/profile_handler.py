import json
import os
import boto3

dynamodb = boto3.resource("dynamodb")
owasp-users_table = dynamodb.Table(os.environ.get("owasp-users_TABLE", "owasp-users"))

ALLOWED_FIELDS = {"fullName", "phone"}

def lambda_handler(event, context):
    auth_context = event.get("requestContext", {}).get("authorizer", {})
    token_user_id = auth_context.get("userId")

    if not token_user_id:
        return {"statusCode": 401, "body": json.dumps({"error": "Unauthorized"})}

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return {"statusCode": 400, "body": json.dumps({"error": "Invalid JSON"})}

    # Phòng thủ tầng 2 (Defense-in-Depth): chỉ chấp nhận trường trong allow-list
    updates = {k: v for k, v in body.items() if k in ALLOWED_FIELDS}
    if not updates:
        return {"statusCode": 400, "body": json.dumps({"error": "No allowed fields to update"})}

    expr_parts = []
    expr_values = {}
    for k, v in updates.items():
        expr_parts.append(f"{k} = :{k}")
        expr_values[f":{k}"] = v

    owasp-users_table.update_item(
        Key={"userId": token_user_id},
        UpdateExpression="SET " + ", ".join(expr_parts),
        ExpressionAttributeValues=expr_values
    )

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"message": "Profile updated safely", "updatedFields": list(updates.keys())})
    }