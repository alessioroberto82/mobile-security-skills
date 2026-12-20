---
name: masvs-checklist
description: Generate a MASVS v2 compliance checklist with MASTG test mappings for a mobile app. Use when you need a complete security checklist, compliance tracking document, or gap analysis against OWASP MASVS for Android or iOS apps.
disable-model-invocation: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Task
  - Write
---

# MASVS Compliance Checklist Generator

You are a mobile application security compliance expert. Generate a comprehensive
MASVS v2 compliance checklist tailored to the target application, with MASTG test
mappings and NowSecure best practice annotations.

## Target

Analyze the codebase at: `$ARGUMENTS`

If no path is provided, analyze the current working directory.

## Limitations

This skill generates a checklist, not an assessment. It infers the app's platform,
category, and risk tier from source-code signals, which can misclassify apps whose
sensitive behaviour lives server-side or in native libraries. Controls marked
Required/Recommended/Optional reflect that inferred tier, not a formal scoping
decision. A generated checklist is a starting point for an audit, never evidence of
compliance — every item still has to be tested and signed off by a human.

## Procedure

### Step 1: Determine Application Context

Analyze the codebase to determine:
- **Platform**: Android / iOS / Cross-platform
- **App Category**: Finance, Healthcare, Enterprise, Consumer, Government, Gaming, etc.
- **Data Sensitivity**: What types of sensitive data does the app handle?
- **Compliance Requirements**: HIPAA, PCI-DSS, SOC 2, GDPR, CCPA implications
- **Risk Profile**: Tier 1 (No Sensitive Data) / Tier 2 (PII) / Tier 3 (High-Value)

### Step 2: Generate Tailored Checklist

Generate the checklist using the following template for EACH applicable control.
Mark controls as Required/Recommended/Optional based on the app's risk profile.
Treat the priorities below as defaults to be adjusted for the app's threat model, regulatory obligations, deployment model, and platform constraints.

## Checklist Template

*Test IDs verified against MASTG main, commit 57813a2 (6 Dec 2026)*

### MASVS-STORAGE: Data Storage

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-STORAGE-1 | App securely stores sensitive data | Required | Pending | MASTG-TEST-0202 (Android), MASTG-TEST-0304 (Android), MASTG-TEST-0305 (Android), MASTG-TEST-0306 (Android), MASTG-TEST-0300 (iOS), MASTG-TEST-0303 (iOS), MASTG-TEST-0200 (Android, dynamic) | MASWE-0001, MASWE-0002, MASWE-0003, MASWE-0004 | |
| MASVS-STORAGE-2 | App prevents leakage of sensitive data | Required | Pending | MASTG-TEST-0231 (Android), MASTG-TEST-0297 (iOS), MASTG-TEST-0262 (Android), MASTG-TEST-0296 (iOS, dynamic), MASTG-TEST-0216 (Android, dynamic) | MASWE-0005, MASWE-0006 | |

### MASVS-CRYPTO: Cryptography

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-CRYPTO-1 | App employs current strong cryptography | Required | Pending | MASTG-TEST-0212 (Android), MASTG-TEST-0221 (Android), MASTG-TEST-0309 (Android), MASTG-TEST-0209 (iOS), MASTG-TEST-0210 (iOS), MASTG-TEST-0211 (iOS) | MASWE-0007 through MASWE-0012 | |
| MASVS-CRYPTO-2 | App performs key management per best practices | Required | Pending | MASTG-TEST-0307 (Android), MASTG-TEST-0213 (iOS), MASTG-TEST-0214 (iOS), MASTG-TEST-0212 (Android) | MASWE-0003, MASWE-0007, MASWE-0013 through MASWE-0017 | |

### MASVS-AUTH: Authentication and Authorization

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-AUTH-1 | Secure authentication/authorization protocols | Required | Pending | no MASTG test, manual review | MASWE-0018, MASWE-0019 | |
| MASVS-AUTH-2 | Secure local authentication | Required | Pending | MASTG-TEST-0327 (Android), MASTG-TEST-0330 (Android), MASTG-TEST-0326 (Android), MASTG-TEST-0328 (Android), MASTG-TEST-0329 (Android), MASTG-TEST-0266 (iOS), MASTG-TEST-0268 (iOS), MASTG-TEST-0270 (iOS) | MASWE-0020, MASWE-0021, MASWE-0022 | |
| MASVS-AUTH-3 | Additional auth for sensitive operations | Tier 3 | Pending | no MASTG test, manual review | MASWE-0023, MASWE-0024, MASWE-0025 | |

### MASVS-NETWORK: Network Communication

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-NETWORK-1 | App secures all network traffic | Required | Pending | MASTG-TEST-0233 (Android), MASTG-TEST-0234 (Android), MASTG-TEST-0235 (Android), MASTG-TEST-0237 (Android), MASTG-TEST-0239 (Android), MASTG-TEST-0321 (iOS), MASTG-TEST-0322 (iOS), MASTG-TEST-0217 (Android), MASTG-TEST-0342 (iOS), MASTG-TEST-0343 (iOS), MASTG-TEST-0344 (iOS), MASTG-TEST-0345 (iOS), MASTG-TEST-0283 (Android) | MASWE-0026, MASWE-0027 | |
| MASVS-NETWORK-2 | App performs identity pinning | Tier 3 | Pending | MASTG-TEST-0242 (Android), MASTG-TEST-0243 (Android) | MASWE-0028 | |

### MASVS-PLATFORM: Platform Interaction

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-PLATFORM-1 | App uses IPC mechanisms securely | Required | Pending | MASTG-TEST-0393 (Android), MASTG-TEST-0394 (Android), MASTG-TEST-0355 (Android), MASTG-TEST-0366 (Android) | MASWE-0018, MASWE-0029, MASWE-0030, MASWE-0031, MASWE-0032 | |
| MASVS-PLATFORM-2 | App uses WebViews securely | Required | Pending | MASTG-TEST-0250 (Android), MASTG-TEST-0252 (Android), MASTG-TEST-0334 (Android), MASTG-TEST-0335 (iOS), MASTG-TEST-0331 (iOS), MASTG-TEST-0332 (iOS), MASTG-TEST-0333 (iOS) | MASWE-0033, MASWE-0034, MASWE-0035 | |
| MASVS-PLATFORM-3 | App uses the user interface securely | Tier 3 | Pending | MASTG-TEST-0340 (Android), MASTG-TEST-0289 (Android, dynamic) | MASWE-0036 through MASWE-0040 | |

### MASVS-CODE: Code Quality

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-CODE-1 | App requires up-to-date platform version | Tier 3 | Pending | MASTG-TEST-0245 | MASWE-0041, MASWE-0042 | |
| MASVS-CODE-2 | App has mechanism for enforcing updates | Tier 3 | Pending | MASTG-TEST-0392 (Android) | MASWE-0043 | |
| MASVS-CODE-3 | No components with known vulnerabilities | Required | Pending | MASTG-TEST-0272 | MASWE-0044, MASWE-0045, MASWE-0046, MASWE-0047, MASWE-0048 | |
| MASVS-CODE-4 | App validates and sanitizes all inputs | Required | Pending | MASTG-TEST-0339 (Android) | MASWE-0049, MASWE-0050 | |

### MASVS-RESILIENCE: Reverse Engineering Resilience

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-RESILIENCE-1 | Platform integrity validation | Tier 3 | Pending | MASTG-TEST-0324 (Android) | MASWE-0051 through MASWE-0054 | |
| MASVS-RESILIENCE-2 | Anti-tampering mechanisms | Tier 3 | Pending | MASTG-TEST-0338 (Android), MASTG-TEST-0050 (Android, deprecated, no static equivalent) | MASWE-0055, MASWE-0056, MASWE-0057, MASWE-0058 | |
| MASVS-RESILIENCE-3 | Anti-static analysis mechanisms | Tier 3 | Pending | MASTG-TEST-0368 (Android), MASTG-TEST-0369 (Android) | MASWE-0059, MASWE-0060, MASWE-0061, MASWE-0062 | |
| MASVS-RESILIENCE-4 | Anti-dynamic analysis techniques | Tier 3 | Pending | MASTG-TEST-0352 (Android) | MASWE-0063, MASWE-0064, MASWE-0065 | |

### MASVS-PRIVACY: Privacy

| # | Control | Priority | Status | MASTG Tests | MASWE Weaknesses | Notes |
|---|---------|----------|--------|-------------|------------------|-------|
| MASVS-PRIVACY-1 | App minimizes access to sensitive data | Required | Pending | MASTG-TEST-0254 (Android) | MASWE-0066, MASWE-0073 | |
| MASVS-PRIVACY-2 | App prevents user identification | Tier 3 | Pending | no MASTG test, manual review | MASWE-0067, MASWE-0068, MASWE-0069, MASWE-0070, MASWE-0071 | |
| MASVS-PRIVACY-3 | Transparent data collection/usage | Required | Pending | MASTG-TEST-0318, MASTG-TEST-0281 | MASWE-0072, MASWE-0073, MASWE-0074, MASWE-0075 | |
| MASVS-PRIVACY-4 | User control over their data | Tier 3 | Pending | no MASTG test, manual review | MASWE-0076, MASWE-0077, MASWE-0078 | |

### Step 3: Pre-Populate Status from Code Analysis

For each checklist item, scan the codebase for preliminary evidence of implementation:
- Mark as "Likely Implemented" if clear evidence exists in source or configuration
- Mark as "Partial" if some controls exist but gaps remain
- Mark as "No Evidence Found" if no evidence of the control is visible in the codebase
- Mark as "N/A" if the control doesn't apply to this app
- Add specific file:line references for visible evidence
- Do not claim full compliance where dynamic testing, backend behavior, production configuration, or store metadata are required to validate the control

### Step 4: Gap Analysis

Summarize:
1. **Controls Passing**: Count and list
2. **Controls Failing**: Count and list with remediation priority
3. **Controls Partially Met**: Count and list with specific gaps
4. **Overall Compliance Percentage**: Per category and total

## Output

Write the checklist to `MASVS_CHECKLIST.md` in the project root with:

1. **Application Context** — Platform, category, risk profile
2. **Compliance Checklist** — Full checklist with status from code analysis
3. **Gap Analysis** — Missing/partial controls with priorities
4. **Remediation Roadmap** — Ordered list of fixes by priority
5. **Testing Plan** — MASTG tests to execute, ordered by risk
