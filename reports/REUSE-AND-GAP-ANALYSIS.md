# Reuse and gap analysis

The reviewed first pack covers saved HTTP, authorization comparison, browser response controls, SARIF and report validation. Existing tool integrations with suitable evidence value include Trail of Bits’ Semgrep SARIF merge and CodeQL artifact-quality checker. Generic SARIF import is preferred for the initial pack. The specialized utilities can be used when their narrower provenance or quality requirements apply.

No equivalent reviewed implementation currently closes three specific gaps in this pipeline:

1. **Reviewed operation mapping.** The current projection and HAR bridge consume reviewed host, tenant, route and operation identities. A reusable mapping across declared OpenAPI/Postman operations and observed captures remains unverified. Validate the existing parsers before writing only the mapping layer.
2. **Standalone staging and output adapters.** Bridge bounded files into stdin for the community checkers and translate validator exits into compact JSON. Reuse the runner and projection.
3. **Common evidence correlation.** Preserve producer namespace and provenance when comparing findings and authorization observations. Establish a stable correlation rule with synthetic fixtures before implementing it.

Offline extraction from supplied JS assets, session lifecycle evidence, business-logic verification, Burp and ZAP imports, and evidence handling for other listed tools remain unverified in this selection. The review does not establish ecosystem-wide absence or justify replacing an existing parser. The catalog does not select active reconnaissance or autonomous offensive workflows.
