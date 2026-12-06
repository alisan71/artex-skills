# mitmproxy/mitmproxy

Canonical repository [mitmproxy/mitmproxy](https://github.com/mitmproxy/mitmproxy). Inspected `96f268eeb1845a5d269a2081bcfb3bef34b438ac` on `main`. Commit timestamp 2026-12-05T11:43:21Z; archived False; latest release observation v12.3.1 2026-10-25T23:25:13Z. Root license metadata `MIT`. Scope 1289 tree paths and 15 selected source files. Full source hashes are in [sources.json](../sources.json).

## Source-level observations

Cookie parsing and HAR mapping are code-level helpers; SaveHar is a lifecycle add-on around flow capture. A parser can run on saved artifacts, but importing flow objects brings broader dependencies. [mitmproxy/net/http/cookies.py](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/mitmproxy/net/http/cookies.py) · [mitmproxy/io/har.py](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/mitmproxy/io/har.py) · [mitmproxy/addons/savehar.py](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/mitmproxy/addons/savehar.py) · [test/mitmproxy/net/http/test_cookies.py](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/test/mitmproxy/net/http/test_cookies.py)

## Dependencies, policy, and tests

[LICENSE](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/LICENSE) · [README.md](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/README.md) · [SECURITY.md](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/SECURITY.md) · [pyproject.toml](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/pyproject.toml)

[test/mitmproxy/addons/test_savehar.py](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/test/mitmproxy/addons/test_savehar.py) · [test/mitmproxy/io/test_har.py](https://github.com/mitmproxy/mitmproxy/blob/96f268eeb1845a5d269a2081bcfb3bef34b438ac/test/mitmproxy/io/test_har.py) Tests were read as evidence only.

## Boundaries and disposition

Prefer cookie parser semantics and fixtures only. ARTEX already intercepts and imports HAR. Avoid an additional proxy or blind import of rich flows with credentials.

Operational behavior, hard performance guarantees, and unreviewed provider or service routes remain unverified.
