import base64
import hashlib
import hmac
import json
import os
import time
import boto3

dynamodb = boto3.resource("dynamodb")
owasp-users_table = dynamodb.Table(os.environ.get("owasp-users_TABLE", "owasp-users"))
JWT_SECRET = os.environ.get("JWT_SECRET", "owasp-lab-super-secret-2026")

def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")

def create_jwt(payload: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    h_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{h_b64}.{p_b64}".encode("utf-8")
    sig = hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{h_b64}.{p_b64}.{_b64url_encode(sig)}"

def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return {"statusCode": 400, "body": json.dumps({"error": "Invalid JSON"})}

    user_id = body.get("userId")
    password = body.get("password")
    if not user_id or not password:
        return {"statusCode": 400, "body": json.dumps({"error": "Missing userId or password"})}

    resp = owasp-users_table.get_item(Key={"userId": user_id})
    user = resp.get("Item")
    if not user or user.get("password") != password:
        return {"statusCode": 401, "body": json.dumps({"error": "Invalid credentials"})}

    now = int(time.time())
    payload = {
        "userId": user["userId"],
        "role": "admin" if user.get("isAdmin") else "user",
        "iat": now,
        "exp": now + 3600 
    }
    token = create_jwt(payload)
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"token": token, "userId": user["userId"]})
    }