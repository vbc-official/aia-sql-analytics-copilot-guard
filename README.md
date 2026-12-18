# Thiết kế trợ lý truy vấn SQL chỉ đọc (Read-only) an toàn cho phân tích dữ liệu

> **Nhóm chuyên môn:** AI Agent, Tự động hóa & BI Dữ liệu | **Kho độc lập:** `vbc-official/aia-sql-analytics-copilot-guard` | **Giấy phép:** MIT

Xây dựng Text-to-SQL Analytics Copilot cho phép nhân sự nghiệp vụ hỏi số liệu bằng tiếng Việt tự nhiên, với kiến trúc bảo mật nhiều lớp: tài khoản DB chỉ đọc (Read-only), Semantic Layer chống hiểu sai cột, AST SQL Parser chặn lệnh ghi/xóa và giới hạn LIMIT/Timeout.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Thiết kế trợ lý truy vấn SQL chỉ đọc (Read-only) an toàn cho phân tích dữ liệu** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Nhân viên Marketing, Sales, Vận hành liên tục phải nhờ đội Data/IT viết giúp các câu truy vấn SQL đơn giản để lấy số liệu báo cáo.
- Doanh nghiệp muốn triển khai trợ lý hỏi đáp dữ liệu trực tiếp trên Database nhưng lo ngại AI sinh ra câu lệnh DELETE/UPDATE, lộ bảng lương hoặc chạy truy vấn nặng làm sập DB chính.
- Cấu trúc bảng trong database có nhiều tên cột viết tắt khó hiểu khiến AI hay join nhầm bảng hoặc tính sai doanh thu.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `aia-sql-analytics-copilot-guard` để thực hiện: Thiết kế trợ lý truy vấn SQL chỉ đọc (Read-only) an toàn cho phân tích dữ liệu."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Thiết kế trợ lý truy vấn SQL chỉ đọc (Read-only) an toàn cho phân tích dữ liệu."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Thiết kế trợ lý truy vấn SQL chỉ đọc (Read-only) an toàn cho phân tích dữ liệu."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Nguyên tắc Đặc quyền tối thiểu (Least Privilege): kết nối qua user database riêng chỉ có quyền SELECT trên các View/Bảng được phép (Read-only Replica).
- Bảo vệ hạ tầng truy vấn: kiểm soát cú pháp bằng SQL AST Parser (chỉ cho phép SELECT/WITH), bắt buộc `LIMIT`, đặt `statement_timeout` và chặn `SELECT *` trên bảng lớn.
- Bảo mật mức dòng và cột (Row/Column-level Security): loại bỏ các bảng/cột nhạy cảm (mật khẩu, token, lương, CCCD) khỏi schema cung cấp cho LLM.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Loại Database & Hạ tầng** | PostgreSQL, MySQL, BigQuery, ClickHouse hoặc DuckDB; có bản sao Read Replica hay không. |
| **Danh sách bảng/View được phép truy vấn** | Tập con các bảng phân tích đã loại trừ bảng PII nhạy cảm và tài chính mật. |
| **Tài liệu ngữ nghĩa (Schema & Business Glossary)** | Giải thích ý nghĩa từng bảng, khóa ngoại, giá trị enum (ví dụ `status = 3` nghĩa là Hoàn thành) và công thức KPI chuẩn. |
| **Giới hạn tài nguyên cho phép** | Thời gian chạy tối đa (ví dụ 10 giây) và số dòng trả về tối đa (ví dụ 1,000 dòng). |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Loại Database & Hạ tầng": "<PostgreSQL, MySQL, BigQuery, ClickHouse hoặc Duc>",
  "Danh sách bảng/View được phép truy vấn": "<Tập con các bảng phân tích đã loại trừ bảng PII >",
  "Tài liệu ngữ nghĩa (Schema & Business Glossary)": "<Giải thích ý nghĩa từng bảng, khóa ngoại, giá tr>",
  "Giới hạn tài nguyên cho phép": "<Thời gian chạy tối đa (ví dụ 10 giây) và số dòng>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Thiết lập tầng dữ liệu Read-only và ẩn cột nhạy cảm
  - Tạo user database chuyên biệt chỉ có quyền `SELECT` trên một schema/tập View riêng (ví dụ `analytics_views`) đã loại bỏ sẵn các cột PII nhạy cảm.
  - Cấu hình `statement_timeout` (ví dụ 10,000 ms) ở mức session/user để tự động ngắt các câu SQL quá nặng.

### Bước 2: Xây dựng Semantic Context & Few-shot SQL chuẩn
  - Viết mô tả ngắn gọn cho từng bảng/cột quan trọng kèm mối quan hệ JOIN chuẩn và quy tắc lọc mặc định (ví dụ luôn lọc `is_deleted = false`).
  - Cung cấp 10-15 cặp Câu hỏi tiếng Việt - Câu SQL mẫu đại diện cho các phép tính KPI phức tạp của công ty.

### Bước 3: Cài đặt bộ kiểm duyệt SQL (SQL Guardrail / AST Validator)
  - Trước khi thực thi bất kỳ câu SQL nào do AI sinh ra, dùng SQL Parser (như sqlglot) phân tích cây cú pháp: từ chối ngay nếu có bất kỳ lệnh nào ngoài `SELECT`/`CTE WITH` (cấm INSERT, UPDATE, DELETE, DROP, ALTER, COPY, GRANT).
  - Tự động kiểm tra hoặc chèn thêm `LIMIT 500` nếu câu lệnh trả về danh sách chi tiết chưa có LIMIT, và chỉ cho phép chạy tối đa 1 statement mỗi lượt.

### Bước 4: Thực thi an toàn, tự sửa lỗi cú pháp và giải thích kết quả
  - Chạy câu SQL qua lớp bảo vệ; nếu DB báo lỗi cú pháp/tên cột, gửi thông báo lỗi cho LLM tự sửa tối đa 2 lần.
  - Trả về kết quả kèm bảng số liệu, câu SQL đã chạy (để người dùng kiểm chứng) và giải thích ngắn gọn phạm vi dữ liệu vừa lấy.

### Bước 5: Ghi log kiểm toán và bổ sung bộ câu hỏi mẫu
  - Lưu toàn bộ lịch sử: Ai hỏi - Câu hỏi - SQL sinh ra - Thời gian chạy - Thành công/Lỗi để đội Data rà soát định kỳ.
  - Đưa các câu hỏi đúng và hữu ích vào thư viện mẫu để tăng độ chính xác cho lần sau.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Phòng thủ chiều sâu (Defense in Depth): Lớp 1 (Prompt chỉ sinh SELECT) + Lớp 2 (AST Parser chặn mọi DDL/DML/Multi-statement) + Lớp 3 (DB User chỉ có quyền SELECT trên Read Replica + Timeout).
- Quy tắc minh bạch SQL: Mọi con số trả lời cho người dùng phải đi kèm câu SQL thực tế đã chạy, không trả lời số liệu mà không có truy vấn.
- Chống Prompt Injection qua dữ liệu: Dữ liệu text đọc từ DB tuyệt đối không được đưa ngược lại làm chỉ dẫn hệ thống.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Chỉ dựa vào lời dặn trong System Prompt 'không được xóa dữ liệu' mà vẫn cấp quyền admin DB cho tài khoản kết nối.
- [!] Không giải thích mã trạng thái (status = 1, 2, 3) trong schema khiến AI tự đoán status = 1 là thành công trong khi thực tế là đã hủy.
- [!] Chạy trực tiếp trên Database Production đang phục vụ khách hàng mua sắm mà không có timeout, dẫn đến khóa bảng hoặc chậm hệ thống.

### Checklist đầu ra bắt buộc
- [ ] Cấu hình DB User Read-only + View phân tích đã lọc bỏ cột PII và đặt timeout.
- [ ] Tài liệu Semantic Schema & 10-15 cặp Few-shot Question-to-SQL chuẩn nghiệp vụ.
- [ ] Module SQL AST Validator chặn DDL/DML, multi-statement và ép LIMIT.
- [ ] Hệ thống Audit Log lưu vết toàn bộ câu hỏi và câu SQL đã thực thi.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/aia-sql-analytics-copilot-guard.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\aia-sql-analytics-copilot-guard` (Windows) hoặc `~/.gemini/config/plugins/aia-sql-analytics-copilot-guard` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/aia-sql-analytics-copilot-guard/` vào `.agents/skills/aia-sql-analytics-copilot-guard` hoặc `.claude/skills/aia-sql-analytics-copilot-guard`.

### Cấu trúc tệp trong Repository
```text
aia-sql-analytics-copilot-guard/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/aia-sql-analytics-copilot-guard/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
