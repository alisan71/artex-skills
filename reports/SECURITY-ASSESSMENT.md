# Security assessment

All three baseline findings were verified again at the original commits. Both medium scanner findings remain open. The low SBOM input-size and recursion finding remains open. Source reachability, conditions and safe-reuse gates are recorded in the [finding records](../audits/security/findings.json). Review also identified integration preconditions for external references, SARIF identity namespaces, and sensitive HTTP artifacts. Those preconditions are documented separately from vulnerability counts.
