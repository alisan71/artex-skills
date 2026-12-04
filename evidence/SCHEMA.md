# Evidence projection v1.0

Use the projection on reviewed producer records. HAR, Postman, OpenAPI and SARIF remain in their own raw evidence stores. The projection accepts a JSON object with a records array. Unknown fields are discarded. The output records the schema version and an allowlisted-metadata redaction status.

Each input record identifies its kind, producer alias, source artifact alias and original record index. Artifact aliases resolve through a separate private registry to pinned source or artifact digests and repository or capture context. The output preserves multiple references when equivalent observations merge.

**Operation records** provide method, scheme, host, port, base path, normalized route, tenant alias, API version alias, operation alias, parameter location/name pairs, a coarse authentication label and optional HTTP response status. Callers must supply reviewed route templates and metadata aliases. The projection preserves route case and trailing slashes, lowercases host and header names, and uses protocol default ports when omitted. Query values, credential fields, bodies and raw messages are excluded.

The operation identity hashes scheme, host, port, base path, tenant, version, method, route and operation alias as an ordered tuple. Two records merge only when the projected observation also agrees. This keeps multiple statuses and auth contexts for one operation. Cross-format deduplication requires the caller to map producer records to the same reviewed scope and operation alias explicitly.

**Finding records** provide producer, an explicit namespace, rule, reviewed occurrence alias and level. Finding identity hashes the producer, namespace, rule and occurrence. Evidence aliases and occurrence aliases must contain no credentials. There is no universal matching across producers.

Input is capped at 256 KiB, 256 records, 64 parameters per operation and 256 characters per route. The stdin interface opens no paths. The optional Linux staged-file interface opens one fixed-format basename relative to the launcher-chosen working directory and rejects links, non-regular files and oversized inputs. Output is stable JSON. Invalid input yields a fixed error and status 2.

Allowlisting cannot detect secrets intentionally placed into permitted metadata strings. Restrict those fields to trusted aliases, reviewed route templates and validated parameter names. Keep the staging directory private and supply fresh fixture or artifact files.
