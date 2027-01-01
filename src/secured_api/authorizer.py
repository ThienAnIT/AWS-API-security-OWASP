import base64
import hashlib
import hmac
import json
import os
import time

JWT_SECRET = os.environ.get("JWT_SECRET", "owasp-lab-super-secret-2026")

def _b64url_decode(data: str) -> bytes:
    padding = '=' * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)

def verify_jwt(token: str):
    parts = token.split('.')
    if len(parts) != 3:
        raise ValueError("Invalid token format")
    header_b64, payload_b64, sig_b64 = parts

    signing_input = f"{header_b64}.{payload_b64}".encode("utf-8")
    expected_sig = hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
    actual_sig = _b64url_decode(sig_b64)

    if not hmac.compare_digest(expected_sig, actual_sig):
        raise ValueError("Invalid signature")

    payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    if payload.get("exp", 0) < int(time.time()):
        raise ValueError("Token expired")
    return payload

def generate_policy(principal_id: str, effect: str, resource: str, context: dict = None):
    # Dùng wildcard * trên methodArn để áp dụng cho toàn bộ route cùng stage sau khi cache
    base_arn = "/".join(resource.split("/")[:2]) + "/*"
    policy = {
        "principalId": principal_id,
        "policyDocument": {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Action": "execute-api:Invoke",
                    "Effect": effect,
                    "Resource": base_arn
                }
            ]
        }
    }
    if context:
        policy["context"] = context
    return policy

def lambda_handler(event, context):
    auth_header = event.get("authorizationToken", "")
    method_arn = event.get("methodArn", "*")

    if not auth_header.startswith("Bearer "):
        raise Exception("Unauthorized")  # API Gateway trả về 401

    token = auth_header.replace("Bearer ", "", 1).strip()
    try:
        payload = verify_jwt(token)
        user_id = str(payload["userId"])
        role = str(payload.get("role", "user"))
        return generate_policy(
            principal_id=user_id,
            effect="Allow",
            resource=method_arn,
            context={"userId": user_id, "role": role}
        )
    except Exception:
        raise Exception("Unauthorized")  # API Gateway trả về 401