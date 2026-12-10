# API Security per the OWASP API Security Top 10 on API Gateway

- **Môn học:** Cloud Computing (Đợt 2 - HK1 2026-2027)
- **GVHD:** ThS. Huỳnh Xuân Phụng
- **Nhóm thực hiện:** Security & Compliance
- **Môi trường triển khai:** AWS Learner Lab (`us-east-1`, IAM Role: `LabRole`)

## Cấu trúc thư mục dự án

```text
aws-api-security-owasp/
├── README.md                        # Tổng quan đồ án và hướng dẫn triển khai
├── docs/                            # Sơ đồ kiến trúc, đặc tả API và báo cáo
│   ├── architecture-diagram.png     # Sơ đồ kiến trúc hệ thống
│   ├── api-spec.yaml                # Đặc tả API Contract (OpenAPI)
│   └── reports/                     # Báo cáo tiến độ hàng tuần & Before/After Report
├── src/                             # Mã nguồn AWS Lambda
│   ├── v1-vulnerable/               # Bản API có chủ đích chứa lỗ hổng OWASP
│   └── v2-secured/                  # Bản API đã khắc phục (Lambda Authorizer + AuthZ)
├── iac/                             # Infrastructure as Code (CloudFormation / SAM)
│   └── template.yaml                # Template dựng nhanh toàn bộ hạ tầng AWS
├── tests/                           # Công cụ & kết quả kiểm thử bảo mật
│   ├── postman/                     # Postman Collection kiểm thử chức năng & tấn công
│   └── zap-reports/                 # Báo cáo quét lỗ hổng từ OWASP ZAP
└── evidence/                        # Minh chứng triển khai thực tế (Screenshots)
    ├── week1-foundation/            # IAM LabRole, S3, DynamoDB, Resource Tags
    ├── week2-vulnerable/            # Minh chứng khai thác lỗ hổng (Before)
    ├── week3-remediation/           # Minh chứng cấu hình WAF, Validation, CloudWatch
    └── week4-billing/               # Báo cáo chi phí & dọn dẹp tài nguyên
