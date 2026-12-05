# Markdown fence check

Run `python3 markdown_fences.py < sanitized-report.md`. The program reads at most 256 KiB and outputs three metadata fields. Exit 0 means balanced fences, 1 means an unclosed fence, and 2 means invalid UTF-8 or size above the limit. The program opens no files and does not print the report text. Use it as an offline formatting check before sharing a report. Evidence Projection v1.0 continues to own evidence records and redaction.

The extracted helper is from ARTEX-Pro’s report evaluator. The helper body is unchanged and the input bounds and CLI are original changes. [Upstream source](https://github.com/wpsec/ARTEX-Pro/blob/1bc088e1a0edab7db58d6eaafa63c58dda3dfef6/tools/report-eval/evaluate.py#L502-L518) · [License](LICENSE) · [Project notice](NOTICE.txt)
