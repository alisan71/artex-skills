# Security assessment

The [three Phase 2 findings](../audits/security/findings.json) remain open. No patched revisions were independently verified.

Phase 3 fixture tests confirmed that upstream saved-HTTP and finding objects can retain sensitive raw strings. The local projection drops raw values outside its allowlisted metadata fields. It bounds bytes and records, handles duplicate keys and errors deterministically, and confines staged inputs to a single non-linked regular file. Metadata aliases and reviewed route templates remain caller responsibilities. [Fixture results](../evidence/PHASE3-FIXTURE-RESULTS.json) · [Schema and limits](../evidence/SCHEMA.md)
