# Đây là lỗi API2: Broken Authentication
import json
import os
import base64
import boto3

dynamodb = boto3.resource("dynamodb")
owasp-users_TABLE = os.environ.get("owasp-users_TABLE", "owasp-users")

def lambda_handler(event, context):
    """
    POST /login
    [VULNERABLE - API2: Broken Authentication]
    - Kiểm tra mật khẩu dạng plaintext (không hash).
    - Trả về token giả lập chỉ bằng Base64(userId), không ký số (JWT signature), không có thời gian hết hạn.
    """
    try:
        body = json.loads(event.get("body") or "{}")
        user_id = body.get("userId")
        password = body.get("password")

        if not user_id or not password:
            return _response(400, {"message": "userId and password are required"})

        table = dynamodb.Table(owasp-users_TABLE)
        res = table.get_item(Key={"userId": user_id})
        user = res.get("Item")

        if not user or user.get("password") != password:
            return _response(401, {"message": "Invalid credentials"})

        # LỖ HỔNG: Token yếu, ai cũng có thể tự decode/encode Base64 để giả mạo user khác
        weak_token = base64.b64encode(f"{user_id}:{user.get('role', 'user')}".encode()).decode()

        return _response(200, {
            "message": "Login successful (VULNERABLE)",
            "token": weak_token,
            "userId": user_id,
            "isAdmin": user.get("isAdmin", False)
        })
    except Exception as e:
        return _response(500, {"error": str(e)})

def _response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }