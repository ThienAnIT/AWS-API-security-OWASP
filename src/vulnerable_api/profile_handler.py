# Đây là lỗi API3: Mass Assignment
import json
import os
import boto3

dynamodb = boto3.resource("dynamodb")
owasp-users_TABLE = os.environ.get("owasp-users_TABLE", "owasp-users")

def lambda_handler(event, context):
    """
    PUT /owasp-users/profile
    [VULNERABLE - API3: Broken Object Property Level Authorization / Mass Assignment]
    - Nhận thẳng toàn bộ JSON body từ client và ghi đè vào DynamoDB.
    - Kẻ tấn công có thể chèn {"isAdmin": true, "role": "admin"} để leo thang đặc quyền.
    """
    try:
        body = json.loads(event.get("body") or "{}")
        user_id = body.get("userId")

        if not user_id:
            return _response(400, {"message": "userId is required"})

        table = dynamodb.Table(owasp-users_TABLE)
        existing = table.get_item(Key={"userId": user_id}).get("Item")
        if not existing:
            return _response(404, {"message": "User not found"})

        # LỖ HỔNG: Cập nhật tất cả field client gửi lên mà không lọc allow-list
        updated_user = {**existing, **body}
        table.put_item(Item=updated_user)

        return _response(200, {
            "message": "Profile updated (VULNERABLE - Mass Assignment)",
            "user": updated_user
        })
    except Exception as e:
        return _response(500, {"error": str(e)})

def _response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, default=str)
    }