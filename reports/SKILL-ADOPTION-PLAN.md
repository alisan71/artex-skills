# Adoption plan

1. Use the existing Haralyzer fixture and projection immediately for synthetic or authorized saved HAR. Confirm each operation uses a reviewed origin and route mapping. Keep raw HAR local and produce compact JSON.
2. Run the existing authorization checker against bounded, redacted expectation and observation bundles. Before registering it as a runner tool, use the staged-file input bridge, interpret structured output and preserve conflict and unknown states.
3. Use SARIF helpers for saved Semgrep and CodeQL evidence. Retain source-scoped provenance and namespaced fingerprints. Limit raw payload bytes and records and drop sensitive descriptions before publication.
4. Validate browser controls and the two reporting validators with synthetic fixtures inside confined staging. For Node validators, capture exit status without exposing arbitrary diagnostics, keep the schema pinned beside the executable and use only pre-redacted reports.
5. Confirm license obligations for each distributed file and defer all source redistribution until review is complete. Refer to the [pack](../adopted/README.md) for exact versions and notices.

Haralyzer is the strongest runner-ready candidate through the existing evidence bridge. The authorization and browser checkers have compatible skill metadata. A launcher needs to bridge their stdin contract. The two Node validators and generic SARIF library need small wrappers for structured return and data limits. No component is classified as fully native ARTEX verified.
