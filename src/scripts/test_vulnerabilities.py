import time
from concurrent.futures import ThreadPoolExecutor
import requests

# Đã cập nhật đúng Invoke URL mới của stage /v2
BASE_URL = "https://gxeaxiqh4f.execute-api.us-east-1.amazonaws.com/v2"
LOGIN_URL = f"{BASE_URL}/login"
ORDERS_URL = f"{BASE_URL}/users/userA/orders"

print("=== KIỂM THỬ API4: RATE LIMITING (BẮN SONG SONG 30 REQUEST) ===")

# Bước 1: Đăng nhập lấy JWT hợp lệ để vượt qua Lambda Authorizer
login_res = requests.post(
    LOGIN_URL,
    json={"userId": "userA", "password": "password123"},
    timeout=10,
)
if login_res.status_code != 200 or not login_res.json().get("token"):
    raise SystemExit(f"Đăng nhập thất bại: {login_res.status_code} - {login_res.text}")

token = login_res.json()["token"]
headers = {"Authorization": f"Bearer {token}"}

start_time = time.time()
status_counts = {}

def send_req(i):
    try:
        res = requests.get(ORDERS_URL, headers=headers, timeout=10)
        return i, res.status_code
    except Exception as e:
        return i, f"ERR: {e}"

with ThreadPoolExecutor(max_workers=25) as executor:
    for i, code in executor.map(send_req, range(1, 31)):
        status_counts[code] = status_counts.get(code, 0) + 1
        print(f"Request {i:02d}/30 -> Status: {code}")

elapsed = time.time() - start_time
print("\n--- TỔNG KẾT API4 ---")
print(f"Thời gian thực thi: {elapsed:.2f}s")
print(f"Thống kê Status Code: {status_counts}")

if 429 in status_counts:
    print("KẾT QUẢ: ĐÃ VÁ! Có giới hạn Rate Limit (429 Too Many Requests).")
else:
    print("KẾT QUẢ: Chưa chạm ngưỡng 429 (hãy tăng max_workers hoặc số request).")