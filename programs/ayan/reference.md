# AYAN Bug Bounty — Web Scope and Policy Reference

Source: https://ayanco.com/bugbounty/#bugbounty-report
Basis: program text supplied by the operator. Current official terms must be checked before testing.

## In-scope web properties

- https://ghabzino.com/
- https://pishkhan24.com/
- https://khalafi.ir/
- https://organization.ghabzino.com/
- https://api.ghabzino.com/
- https://counter.ghabzino.com/

The program also lists Android and iOS apps for Ghabzino and Android for Pishkhan24. Mobile assessment is excluded from this operator's current project. Do not infer wildcard, direct-IP or third-party authorization.

## Accepted vulnerability categories (program policy)

- Business Logic
- Server-Side Request Forgery (SSRF)
- XML External Entity (XXE)
- SQL Injection
- Insecure Direct Object References (IDOR)
- Authorization Flaws
- Server-Side Code Execution
- Data Leakage
- SMS bombing
- Authentication Flaws

These categories describe reporting eligibility, not unrestricted permission to execute tests.

## Non-accepted categories

- Password complexity
- Username / email enumeration
- Disclosure of JavaScript API keys (e.g. map service keys)
- CSRF and CORS misconfiguration with no security impact
- Missing secure flag in Cookie
- Missing secure HTTP headers
- Disclosure of server or software version numbers
- Reports extracted from vulnerability scans
- Clickjacking
- Brute-force
- Self XSS
- Missing best practices in SSL/TLS configuration
- DOS and DDOS (Application and Network)
- Social Engineering
- Lack of SPF/DKIM/DMARC implementation
- Cross-Site Scripting (XSS)

## Program rules

- Preserve confidentiality of information obtained throughout and after participation. The reporter is responsible for consequences of disclosure, alteration, theft or destruction.
- Previously reported vulnerabilities are not eligible for duplicate rewards.
- Out-of-scope reports are not eligible for rewards.
- The same vulnerability across multiple in-scope properties earns only one reward.
- Disruption of in-scope websites or applications is prohibited.
- Reports must include the payload used to identify the issue.
- Findings must be demonstrable and reproducible.
- Rewards are assessed using CVSS.

## Published reward amounts

| Level | Maximum (IRR) |
|---|---:|
| Vital | 2,250,000,000 |
| Critical | 375,000,000 |
| High | 225,000,000 |
| Medium | 75,000,000 |

Review may take up to 15 working days; payment after acceptance may take up to five working days.

## Additional operator restrictions

These are project restrictions, not quoted program terms.

- Automation permission, request limits and test-account conditions are not explicitly established by the supplied policy. Obtain clarification before automated live testing.
- Exclude SMS bombing, real financial transactions, disruptive activity and access to other users' private information.
- Use only explicitly authorized test accounts and data.
- Stop on signs of service degradation or rate limiting.
- Preserve evidence privately; never publish credentials, raw traffic, personal information or findings in this repository.
- Treat scanner output as unverified observations.
- For offline review, use only explicitly authorized saved evidence. Record evidence limitations and distinguish verified findings from hypotheses.
