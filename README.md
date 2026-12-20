# Mobile Security Skills — MASVS/MASTG

One command for mobile security reviews of Android and iOS source code against OWASP MASVS v2: the **router** picks the right skills for your request and returns one merged report. Behind it sit thirteen skills you can also run directly (twelve MASVS/MASTG skills and a MASWE mapper), and a small set of Semgrep rules for CI. Distributed for Claude Code and Codex.

Everything here is **static analysis** — pattern matching and LLM reasoning over source. It finds indicators, not proof. No dynamic testing, no runtime instrumentation, no compliance determination. Findings need verification.

## Install

```bash
/plugin marketplace add alessioroberto82/mobile-security-skills
/plugin install mobile-security-skills
```

Skills are invoked namespaced, e.g. `/mobile-security-skills:mobile-security-router review this PR`.

Or copy `skills/` into `~/.claude/skills/` to use them unnamespaced.

## Start here: the router

```
/mobile-security-skills:mobile-security-router review this PR
/mobile-security-skills:mobile-security-router audit ./app
/mobile-security-skills:mobile-security-router crypto only, ./app
/mobile-security-skills:mobile-security-router how should I store the auth token on Android?
```

You describe what you want; the router decides which skills to run. It is explicit-only: it never starts on its own.

| Your request | What runs |
|---|---|
| Review a PR or diff | OWASP `mobile-code-review` on the diff (if installed), then the MASVS skill for each area the diff touches |
| Audit a whole app | OWASP `mobile-code-review` (if installed), then the MASVS skill for each area with a HIGH or CRITICAL finding. Without OWASP: the eight audit skills in order |
| One MASVS area ("crypto only") | that area's skill only |
| "How do I implement X securely" | `secure-mobile-dev-guide` |
| Add or fix MASWE IDs on findings | `maswe-mapper` |
| Threat model, pentest plan, checklist | the router prints the command to run (those three are explicit-only) |
| Not mobile code | it says so and asks one question |

**One report, always in OWASP finding format** (severity, ID, MASVS/MASWE/MASTG references, location, impact, evidence, remediation, confidence). When two skills flag the same weakness at the same place, you get one finding with the higher severity and a divergence note. Fields a skill did not provide read `Not provided by <skill>`.

**MASWE IDs are re-mapped.** OWASP's bundled data uses MASWE numbering from before August 2026 (a comparison of 132 of its tests with MASTG commit 57813a2 found none citing the same MASWE ID as the current catalog), so when `mobile-code-review` contributes, the router runs `maswe-mapper` on the merged findings and shows the current IDs.

**OWASP's skill is optional.** If [`mobile-code-review`](https://github.com/owasp/secure-agent-playbook) is installed (`npx skills add https://github.com/owasp/secure-agent-playbook --skill mobile-code-review`), the router uses it for PRs and full audits. If not, it uses this plugin's skills and says nothing about it.

Know the area already? Run its skill directly (see below). In Codex: `$mobile-security-router` (generated; run once in Codex CLI 0.178 on a small Android fixture, which produced a merged report; the `$mobile-threat-model` form is untested in Codex).

## Codex

Codex discovers repository skills under `.agents/skills/`. The Codex-compatible
versions in that directory are generated from `skills/`, preserving the Claude
Code plugin as the source of truth.

After editing a source skill, regenerate the Codex versions:

```bash
python3 scripts/sync-codex-skills.py
```

In Codex CLI or the IDE extension, use `/skills` to inspect available skills,
or invoke one explicitly, for example `$secure-storage-audit`. `mobile-threat-model`,
`masvs-checklist`, `mobile-pentest-plan` and `mobile-security-router` are configured
for explicit invocation only.

## The skills behind the router

One skill per MASVS v2 category, plus five cross-cutting ones. Run any of them directly, e.g. `/mobile-security-skills:secure-storage-audit ./app/src/main`.

| Skill | MASVS category |
|---|---|
| `secure-storage-audit` | MASVS-STORAGE |
| `crypto-review` | MASVS-CRYPTO |
| `auth-assessment` | MASVS-AUTH |
| `network-security-check` | MASVS-NETWORK |
| `platform-interaction-review` | MASVS-PLATFORM |
| `code-quality-scan` | MASVS-CODE |
| `resilience-assessment` | MASVS-RESILIENCE |
| `privacy-audit` | MASVS-PRIVACY |
| `masvs-checklist` | all — generates a compliance checklist |
| `mobile-threat-model` | all — STRIDE threat model |
| `mobile-pentest-plan` | all — MASTG-based test plan |
| `secure-mobile-dev-guide` | all — implementation guidance |
| `maswe-mapper` | all — maps findings to current MASWE IDs and corrects old ones |

The nine audit skills map their findings to MASTG test IDs and MASWE weakness IDs (MASTG pinned to commit 57813a2, 6 December 2026; MASWE pinned to commit ec6ba42, December 2026). `mobile-pentest-plan` and `mobile-threat-model` do not.

The skill tables list active static MASTG tests. A test that is dynamic-only is marked "dynamic"; one without a static replacement is marked "deprecated, no static equivalent".

### Checking MASWE references

`maswe-mapper` embeds the MASWE catalog (78 weaknesses, commit `ec6ba42`, after the August 2026 renumbering). To regenerate or verify it:

```bash
git clone --filter=blob:none https://github.com/OWASP/maswe /tmp/maswe
python3 scripts/render-maswe-catalog.py /tmp/maswe ec6ba42 --check   # or --write
```

### Checking MASTG references

MASTG deprecates and renumbers tests over time. To check every MASTG ID in `skills/`, `semgrep-rules/` and this README against a MASTG commit:

```bash
git clone --filter=blob:none https://github.com/OWASP/mastg /tmp/mastg
python3 scripts/check-mastg-ids.py /tmp/mastg 57813a2 /tmp/maswe ec6ba42   # also checks each cited test's MASWE ID against the MASWE pin
```

It fails on IDs that do not exist, are deprecated, or (in `skills/`) are not static tests. A line that says "deprecated" or "dynamic" is allowed to keep such an ID. When you move the pin, update the commit in the paragraph above and re-run `scripts/sync-codex-skills.py`.

## Semgrep rules

17 rules across 6 files, covering the subset of the above that pattern-matches reliably: hardcoded secrets, weak hashes (MD5/SHA-1), DES, ECB mode, weak RNG, cleartext HTTP, missing cert pinning, WebView mixed content, ATS disabled, sensitive data in SharedPreferences/UserDefaults, sensitive data in logs, injection risk.

```
semgrep-rules/
├── android/  storage-kotlin.yaml, crypto-kotlin.yaml, network-kotlin.yaml
├── ios/      storage-swift.yaml, network-swift.yaml
└── common/   owasp-top10.yaml
```

Run locally:

```bash
pip install semgrep
semgrep --config semgrep-rules/ path/to/app
```

In GitHub Actions:

```yaml
name: Security Scan
on: [push, pull_request]
jobs:
  semgrep:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: returntocorp/semgrep-action@v1
        with:
          config: semgrep-rules/
```

These rules exist to carry MASVS/MASTG references in their messages. For broader mobile coverage, layer them on top of the maintained OWASP pack rather than instead of it:

```bash
semgrep --config p/mobsfscan --config semgrep-rules/ path/to/app
```

## Links

- [OWASP MASVS v2](https://mas.owasp.org/MASVS/)
- [OWASP MASTG](https://mas.owasp.org/MASTG/)
- [MASWE catalog](https://mas.owasp.org/MASWE/)
- [Semgrep registry](https://semgrep.dev/r)

## License

MIT.

The MASWE catalog embedded in `maswe-mapper`, and the MASWE weakness titles in the audit skills' "MASWE Weakness Coverage" tables, are adapted from [OWASP MASWE](https://github.com/OWASP/maswe) (commit ec6ba42), licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); those tables stay under the same licence. The steps of `maswe-mapper` follow the skill of the same name in [dweinstein/mobile-security-skills](https://github.com/dweinstein/mobile-security-skills).

`mobile-security-router` adapts the finding format from [OWASP secure-agent-playbook](https://github.com/OWASP/secure-agent-playbook) (`templates/finding.md`, commit 65d4efd), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
