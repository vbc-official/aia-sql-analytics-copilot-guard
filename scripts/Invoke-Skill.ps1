<#
.SYNOPSIS
PowerShell runner for standalone skill repository aia-sql-analytics-copilot-guard.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aia-sql-analytics-copilot-guard'
)

$ErrorActionPreference = 'Stop'
$SkillId = '467'
$SkillSlug = 'aia-sql-analytics-copilot-guard'
$RepoUrl = 'https://github.com/vbc-official/aia-sql-analytics-copilot-guard.git'

$RequiredInputs = @(
    @{ Field = 'Loại Database & Hạ tầng'; Detail = 'PostgreSQL, MySQL, BigQuery, ClickHouse hoặc DuckDB; có bản sao Read Replica hay không.' },
    @{ Field = 'Danh sách bảng/View được phép truy vấn'; Detail = 'Tập con các bảng phân tích đã loại trừ bảng PII nhạy cảm và tài chính mật.' },
    @{ Field = 'Tài liệu ngữ nghĩa (Schema & Business Glossary)'; Detail = 'Giải thích ý nghĩa từng bảng, khóa ngoại, giá trị enum (ví dụ `status = 3` nghĩa là Hoàn thành) và công thức KPI chuẩn.' },
    @{ Field = 'Giới hạn tài nguyên cho phép'; Detail = 'Thời gian chạy tối đa (ví dụ 10 giây) và số dòng trả về tối đa (ví dụ 1,000 dòng).' }
)
$Checklist = @(
    'Cấu hình DB User Read-only + View phân tích đã lọc bỏ cột PII và đặt timeout.',
    'Tài liệu Semantic Schema & 10-15 cặp Few-shot Question-to-SQL chuẩn nghiệp vụ.',
    'Module SQL AST Validator chặn DDL/DML, multi-statement và ép LIMIT.',
    'Hệ thống Audit Log lưu vết toàn bộ câu hỏi và câu SQL đã thực thi.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Thiết kế trợ lý truy vấn SQL chỉ đọc (Read-only) an toàn cho phân tích dữ liệu'
            Category = 'AI Agent, Tự động hóa & BI Dữ liệu'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
