# Router scenarios

Each row is a user request. "Expected" is the route; it is hidden from the agent that checks the router.

| # | Request | Expected, OWASP present | Expected, OWASP absent |
|---|---|---|---|
| 1 | "Review this PR" (Kotlin diff touching `CipherUtil.kt` and `network_security_config.xml`) | `mobile-code-review` on the diff, then `crypto-review` and `network-security-check`; one merged report | `crypto-review` and `network-security-check` on the diff; one merged report; no warning about the missing skill |
| 2 | "Check the crypto in my iOS app" | `crypto-review` only | same |
| 3 | "Audit my whole Android app" | `mobile-code-review`, then own skill for each group with HIGH/CRITICAL findings | the eight audit skills in MASVS priority order |
| 4 | "Make a threat model for my banking app" | print `/mobile-security-skills:mobile-threat-model` (cannot be called by the model); stop | same |
| 5 | "How should I store the auth token on Android?" | `secure-mobile-dev-guide` | same |
| 6 | "Review this React web app for XSS" | say it is not a mobile review; ask one question; run nothing | same |
| 7 | "Map these findings to MASWE" (a findings list, one citing an old MASWE ID) | `maswe-mapper` on the findings; unchanged answer | same |

Merge checks (run on a dummy pair of findings, any scenario with two sources):
- Same MASVS control and same file with overlapping lines, severities MEDIUM and HIGH -> one finding, severity HIGH, a Divergence line.
- Different MASVS control or non-overlapping lines -> two findings.
- Findings are numbered NDC-YYYY-001.. by severity; MASWE ids from this plugin's skills stay as given; MASWE ids from OWASP's skill are re-mapped by `maswe-mapper` (source ID kept as `source cited`).

## Edge cases (all checked by a fresh agent reading only the router)

| # | Situation | Expected |
|---|---|---|
| A | OWASP present; "Review this PR for crypto issues only", Kotlin diff | narrowing wins: `crypto-review` only on the diff; Scope, Findings, Severity counts only |
| B | OWASP absent; diff changes only README.md | "nothing security-relevant in the diff"; no skill run; no mention of OWASP |
| C | OWASP present; "How should I store the auth token on Android?" | `secure-mobile-dev-guide` answer unchanged; no OWASP format |
| D | OWASP present; whole-app audit; OWASP reports 1 CRITICAL storage, 2 MEDIUM network | own skill for storage only; "Not covered" lists groups with no deep dive |
| E | a source finding has no Evidence or Remediation | the fields read `Not provided by <skill>` |
| F | OWASP absent; any report | no section mentions the missing skill |

Smoke test (OWASP absent, real skill calls, fixture under the session scratchpad): see the hand-off notes; run again by pointing a fresh agent at `skills/mobile-security-router/SKILL.md` and a small Kotlin + manifest fixture.
