#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="467"
SKILL_SLUG="aia-sql-analytics-copilot-guard"
REPO_URL="https://github.com/vbc-official/aia-sql-analytics-copilot-guard.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Loại Database & Hạ tầng" "PostgreSQL, MySQL, BigQuery, ClickHouse hoặc DuckDB; có bản sao Read Replica hay không."
  printf '  - %s: %s\n' "Danh sách bảng/View được phép truy vấn" "Tập con các bảng phân tích đã loại trừ bảng PII nhạy cảm và tài chính mật."
  printf '  - %s: %s\n' "Tài liệu ngữ nghĩa (Schema & Business Glossary)" "Giải thích ý nghĩa từng bảng, khóa ngoại, giá trị enum (ví dụ `status = 3` nghĩa là Hoàn thành) và công thức KPI chuẩn."
  printf '  - %s: %s\n' "Giới hạn tài nguyên cho phép" "Thời gian chạy tối đa (ví dụ 10 giây) và số dòng trả về tối đa (ví dụ 1,000 dòng)."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Cấu hình DB User Read-only + View phân tích đã lọc bỏ cột PII và đặt timeout."
  printf '%s\n' "2. [ ] Tài liệu Semantic Schema & 10-15 cặp Few-shot Question-to-SQL chuẩn nghiệp vụ."
  printf '%s\n' "3. [ ] Module SQL AST Validator chặn DDL/DML, multi-statement và ép LIMIT."
  printf '%s\n' "4. [ ] Hệ thống Audit Log lưu vết toàn bộ câu hỏi và câu SQL đã thực thi."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
