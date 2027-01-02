import boto3

# Kết nối tới DynamoDB ở Region us-east-1
dynamodb = boto3.resource("dynamodb", region_name="us-east-1")

owasp-users_table = dynamodb.Table("owasp-owasp-users")
owasp-orders_table = dynamodb.Table("owasp-owasp-orders")

def seed_data():
    print("Đang nạp dữ liệu mẫu vào bảng owasp-owasp-users...")
    owasp-users = [
        {
            "userId": "userA",
            "password": "password123",  # Plaintext (cố tình để minh họa API2 - Broken Auth)
            "fullName": "Nguyen Van A",
            "phone": "0901234567",
            "role": "user",
            "isAdmin": False,
        },
        {
            "userId": "userB",
            "password": "password456",
            "fullName": "Tran Thi B",
            "phone": "0909876543",
            "role": "user",
            "isAdmin": False,
        },
        {
            "userId": "admin",
            "password": "adminSecretPassword",
            "fullName": "System Admin",
            "phone": "0999999999",
            "role": "admin",
            "isAdmin": True,
        },
    ]

    for user in owasp-users:
        owasp-users_table.put_item(Item=user)
        print(f"  + Đã thêm user: {user['userId']}")

    print("Đang nạp dữ liệu mẫu vào bảng owasp-owasp-orders...")
    owasp-orders = [
        {
            "orderId": "ORD-1001",
            "userId": "userA",
            "product": "Laptop Gaming",
            "amount": 25000000,
            "status": "PAID",
        },
        {
            "orderId": "ORD-1002",
            "userId": "userA",
            "product": "Chuột không dây",
            "amount": 500000,
            "status": "PENDING",
        },
        {
            "orderId": "ORD-2001",
            "userId": "userB",
            "product": "iPhone 16 Pro Max (Dữ liệu riêng tư của userB)",
            "amount": 34000000,
            "status": "SHIPPED",
        },
    ]

    for order in owasp-orders:
        owasp-orders_table.put_item(Item=order)
        print(f"  + Đã thêm order: {order['orderId']} (của {order['userId']})")

    print("Hoàn tất nạp dữ liệu mẫu!")

if __name__ == "__main__":
    seed_data()