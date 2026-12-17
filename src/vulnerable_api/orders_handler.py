# Đây là lỗi API1: BOLA
import json
import os
import boto3
from boto3.dynamodb.conditions import Attr

dynamodb = boto3.resource("dynamodb")
ORDERS_TABLE = os.environ.get("ORDERS_TABLE", "Orders")

def lambda_handler(event, context):
    """
    GET /users/{userId}/orders
    [VULNERABLE - API1: Broken Object Level Authorization (BOLA)]
    - Không kiểm tra danh tính người gọi từ Token/Authorizer.
    - Tin tưởng hoàn toàn userId truyền trên URL path -> Ai cũng xem được đơn hàng người khác.
    """
    try:
        path_params = event.get("pathParameters") or {}
        target_user_id = path_params.get("userId")

        if not target_user_id:
            return _response(400, {"message": "Missing userId in path"})

        table = dynamodb.Table(ORDERS_TABLE)
        # Scan đơn giản theo userId để demo trên bảng Orders (PK: orderId)
        res = table.scan(FilterExpression=Attr("userId").eq(target_user_id))
        orders = res.get("Items", [])

        return _response(200, {
            "requestedUserId": target_user_id,
            "count": len(orders),
            "orders": orders
        })
    except Exception as e:
        return _response(500, {"error": str(e)})

def _response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, default=str)
    }