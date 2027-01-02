import time
import requests

BASE_URL = "https://7z7cxrjf58.execute-api.us-east-1.amazonaws.com/v1"

print("=== KIỂM THỬ API4: NO RATE LIMITING (BẮN 25 REQUEST LIÊN TỤC) ===")
start_time = time.time()
status_counts = {}

for i in range(1, 26):
    try:
        res = requests.get(f"{BASE_URL}/owasp-users/userA/owasp-orders", timeout=10)
        code = res.status_code
    except Exception as e:
        code = f"ERR: {e}"
    
    status_counts[code] = status_counts.get(code, 0) + 1
    print(f"Request {i:02d}/25 -> Status: {code}")

elapsed = time.time() - start_time
print("\n--- TỔNG KẾT API4 ---")
print(f"Thời gian thực thi: {elapsed:.2f}s")
print(f"Thống kê Status Code: {status_counts}")

if 429 in status_counts:
    print("KẾT QUẢ: Đã có giới hạn Rate Limit (429).")
else:
    print("KẾT QUẢ: DÍNH LỖ HỔNG API4! Không có bất kỳ request nào bị chặn mã 429 Too Many Requests.")