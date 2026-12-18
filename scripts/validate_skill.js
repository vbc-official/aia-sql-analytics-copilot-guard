#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
