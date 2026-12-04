# Development roadmap

1. Validate one isolated ARTEX task from permission-checked file staging to worker execution and structured result retrieval. Confirm rejection of cross-task file access, runtime timeout and truncated output.
2. Resolve and review pinned dependencies for the Postman SDK, Redocly and oasdiff. Run their existing synthetic fixtures before writing producer-specific adapters.
3. Integrate Haralyzer and the SARIF helpers behind bounded input and explicit redaction mappings. Preserve raw evidence separately and use the v1 projection only for reviewed metadata.
4. Recheck the three security remediation gates when independently verifiable fixes are available.
