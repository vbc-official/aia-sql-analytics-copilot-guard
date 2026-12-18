#!/usr/bin/env python3
"""Python runner and input validator for aia-sql-analytics-copilot-guard."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "467",
  "slug": "aia-sql-analytics-copilot-guard",
  "title": "Thiết kế trợ lý truy vấn SQL chỉ đọc (Read-only) an toàn cho phân tích dữ liệu",
  "description": "Xây dựng Text-to-SQL Analytics Copilot cho phép nhân sự nghiệp vụ hỏi số liệu bằng tiếng Việt tự nhiên, với kiến trúc bảo mật nhiều lớp: tài khoản DB chỉ đọc (Read-only), Semantic Layer chống hiểu sai cột, AST SQL Parser chặn lệnh ghi/xóa và giới hạn LIMIT/Timeout.",
  "category": "AI Agent, Tự động hóa & BI Dữ liệu",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Loại Database & Hạ tầng",
      "detail": "PostgreSQL, MySQL, BigQuery, ClickHouse hoặc DuckDB; có bản sao Read Replica hay không."
    },
    {
      "field": "Danh sách bảng/View được phép truy vấn",
      "detail": "Tập con các bảng phân tích đã loại trừ bảng PII nhạy cảm và tài chính mật."
    },
    {
      "field": "Tài liệu ngữ nghĩa (Schema & Business Glossary)",
      "detail": "Giải thích ý nghĩa từng bảng, khóa ngoại, giá trị enum (ví dụ `status = 3` nghĩa là Hoàn thành) và công thức KPI chuẩn."
    },
    {
      "field": "Giới hạn tài nguyên cho phép",
      "detail": "Thời gian chạy tối đa (ví dụ 10 giây) và số dòng trả về tối đa (ví dụ 1,000 dòng)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Thiết lập tầng dữ liệu Read-only và ẩn cột nhạy cảm",
      "actions": [
        "Tạo user database chuyên biệt chỉ có quyền `SELECT` trên một schema/tập View riêng (ví dụ `analytics_views`) đã loại bỏ sẵn các cột PII nhạy cảm.",
        "Cấu hình `statement_timeout` (ví dụ 10,000 ms) ở mức session/user để tự động ngắt các câu SQL quá nặng."
      ]
    },
    {
      "stepTitle": "Xây dựng Semantic Context & Few-shot SQL chuẩn",
      "actions": [
        "Viết mô tả ngắn gọn cho từng bảng/cột quan trọng kèm mối quan hệ JOIN chuẩn và quy tắc lọc mặc định (ví dụ luôn lọc `is_deleted = false`).",
        "Cung cấp 10-15 cặp Câu hỏi tiếng Việt - Câu SQL mẫu đại diện cho các phép tính KPI phức tạp của công ty."
      ]
    },
    {
      "stepTitle": "Cài đặt bộ kiểm duyệt SQL (SQL Guardrail / AST Validator)",
      "actions": [
        "Trước khi thực thi bất kỳ câu SQL nào do AI sinh ra, dùng SQL Parser (như sqlglot) phân tích cây cú pháp: từ chối ngay nếu có bất kỳ lệnh nào ngoài `SELECT`/`CTE WITH` (cấm INSERT, UPDATE, DELETE, DROP, ALTER, COPY, GRANT).",
        "Tự động kiểm tra hoặc chèn thêm `LIMIT 500` nếu câu lệnh trả về danh sách chi tiết chưa có LIMIT, và chỉ cho phép chạy tối đa 1 statement mỗi lượt."
      ]
    },
    {
      "stepTitle": "Thực thi an toàn, tự sửa lỗi cú pháp và giải thích kết quả",
      "actions": [
        "Chạy câu SQL qua lớp bảo vệ; nếu DB báo lỗi cú pháp/tên cột, gửi thông báo lỗi cho LLM tự sửa tối đa 2 lần.",
        "Trả về kết quả kèm bảng số liệu, câu SQL đã chạy (để người dùng kiểm chứng) và giải thích ngắn gọn phạm vi dữ liệu vừa lấy."
      ]
    },
    {
      "stepTitle": "Ghi log kiểm toán và bổ sung bộ câu hỏi mẫu",
      "actions": [
        "Lưu toàn bộ lịch sử: Ai hỏi - Câu hỏi - SQL sinh ra - Thời gian chạy - Thành công/Lỗi để đội Data rà soát định kỳ.",
        "Đưa các câu hỏi đúng và hữu ích vào thư viện mẫu để tăng độ chính xác cho lần sau."
      ]
    }
  ],
  "rules": [
    "Phòng thủ chiều sâu (Defense in Depth): Lớp 1 (Prompt chỉ sinh SELECT) + Lớp 2 (AST Parser chặn mọi DDL/DML/Multi-statement) + Lớp 3 (DB User chỉ có quyền SELECT trên Read Replica + Timeout).",
    "Quy tắc minh bạch SQL: Mọi con số trả lời cho người dùng phải đi kèm câu SQL thực tế đã chạy, không trả lời số liệu mà không có truy vấn.",
    "Chống Prompt Injection qua dữ liệu: Dữ liệu text đọc từ DB tuyệt đối không được đưa ngược lại làm chỉ dẫn hệ thống."
  ],
  "pitfalls": [
    "Chỉ dựa vào lời dặn trong System Prompt 'không được xóa dữ liệu' mà vẫn cấp quyền admin DB cho tài khoản kết nối.",
    "Không giải thích mã trạng thái (status = 1, 2, 3) trong schema khiến AI tự đoán status = 1 là thành công trong khi thực tế là đã hủy.",
    "Chạy trực tiếp trên Database Production đang phục vụ khách hàng mua sắm mà không có timeout, dẫn đến khóa bảng hoặc chậm hệ thống."
  ],
  "checklist": [
    "Cấu hình DB User Read-only + View phân tích đã lọc bỏ cột PII và đặt timeout.",
    "Tài liệu Semantic Schema & 10-15 cặp Few-shot Question-to-SQL chuẩn nghiệp vụ.",
    "Module SQL AST Validator chặn DDL/DML, multi-statement và ép LIMIT.",
    "Hệ thống Audit Log lưu vết toàn bộ câu hỏi và câu SQL đã thực thi."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
