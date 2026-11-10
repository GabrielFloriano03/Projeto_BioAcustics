#!/usr/bin/env bash
# Rebaixa os relatórios técnicos usados no projeto.
# Os PDFs não são versionados — ver Referencias/README.md
set -u
cd "$(dirname "$0")"

BASE="https://biodcase.github.io/documents"

baixar() {
  local url="$1" out="$2"
  local code
  code=$(curl -sS -L -w "%{http_code}" -o "$out" "$url")
  printf '%s  %s\n' "$code" "$out"
}

baixar "$BASE/challenge2026/technical_reports/hai_task3.technical_report.pdf"        "hai_task3.technical_report.pdf"
baixar "$BASE/challenge2026/technical_reports/guimaraes_task3.technical_report.pdf"  "guimaraes_task3.technical_report.pdf"
baixar "$BASE/challenge2026/technical_reports/You_PKU_task3.technical_report.pdf"    "You_PKU_task3.technical_report.pdf"
baixar "$BASE/challenge2026/technical_reports/Mannini_FBK_task3.technical_report.pdf" "Mannini_FBK_task3.technical_report.pdf"
baixar "$BASE/challenge2025/technical_reports/Oguamanam_task3_technical_report.pdf"  "Oguamanam_task3_technical_report.pdf"
baixar "https://dcase.community/documents/workshop2025/proceedings/DCASE2025Workshop_Carmantini_28.pdf" "Carmantini_BioDCASE2025_overview.pdf"
