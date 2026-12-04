# Token and resource efficiency

Four offline checkers accept bounded inputs and emit structured results. Authorization decisions are grouped by case and returned as statuses with short references. This enables upstream redaction and preprocessing before supplying summaries to an LLM. The SBOM and secret tools also require no LLM, but output and filesystem limits need remediation. No token, CPU, memory or disk benchmarks were measured.
