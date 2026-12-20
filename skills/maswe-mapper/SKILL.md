---
name: maswe-mapper
description: Map mobile security findings to MASWE (Mobile Application Security Weakness Enumeration) IDs from the current catalog. Use to standardize an audit report or a findings table, to add MASWE references, or to correct MASWE IDs from older sources.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
---

# MASWE Weakness Mapper

Map each security finding to the MASWE weakness it matches, using only the catalog below, so that reports carry traceable, current IDs.

The findings to map are in the file, report or text named in the user's request, or in the findings already in this conversation. If none is named, look for `MASVS_CHECKLIST.md` or audit reports in the current directory.

## MASWE catalog

MASWE was renumbered in August 2026 (118 IDs became 78). The table is generated from the [OWASP MASWE](https://github.com/OWASP/maswe) repository by `scripts/render-maswe-catalog.py`; do not edit it by hand. Catalog content: © OWASP MASWE contributors, licensed CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), adapted into a table. The steps and output sections follow the maswe-mapper skill of dweinstein/mobile-security-skills.

<!-- catalog:start MASWE ec6ba42 -->
| MASWE ID | Group | Weakness | MASVS controls |
|---|---|---|---|
| MASWE-0018 | MASVS-AUTH | Lack of Authentication or Authorization on App Components | MASVS-AUTH-1, MASVS-PLATFORM-1, MASVS-STORAGE-2 |
| MASWE-0019 | MASVS-AUTH | Lack of Auto-fill Support for Credential Providers | MASVS-AUTH-1, MASVS-AUTH-3 |
| MASWE-0020 | MASVS-AUTH | Local Authentication Can Be Bypassed | MASVS-AUTH-2, MASVS-CRYPTO-2 |
| MASWE-0021 | MASVS-AUTH | Fallback to Non-biometric Credentials Allowed for Sensitive Transactions | MASVS-AUTH-2 |
| MASWE-0022 | MASVS-AUTH | Crypto Keys Not Invalidated on New Biometric Enrollment | MASVS-AUTH-2, MASVS-CRYPTO-2 |
| MASWE-0023 | MASVS-AUTH | Step-Up Authentication Not Implemented for Sensitive Actions | MASVS-AUTH-3, MASVS-PLATFORM-3 |
| MASWE-0024 | MASVS-AUTH | Sensitive Data Accessible After Session Termination | MASVS-AUTH-3 |
| MASWE-0025 | MASVS-AUTH | Lack of Non-Repudiation for Critical Actions | MASVS-AUTH-3 |
| MASWE-0041 | MASVS-CODE | Running on a Recent Platform Version Not Ensured | MASVS-CODE-1 |
| MASWE-0042 | MASVS-CODE | Latest Platform Version Not Targeted | MASVS-CODE-1 |
| MASWE-0043 | MASVS-CODE | Enforced Updating Not Implemented | MASVS-CODE-2 |
| MASWE-0044 | MASVS-CODE | Dependencies with Known Vulnerabilities | MASVS-CODE-3 |
| MASWE-0045 | MASVS-CODE | Compiler-Provided Security Features Not Used | MASVS-CODE-3, MASVS-CODE-4 |
| MASWE-0046 | MASVS-CODE | Use of Deprecated APIs or Functionality | MASVS-CODE-3, MASVS-CRYPTO-2 |
| MASWE-0047 | MASVS-CODE | Using Non-Standard APIs for Security-Critical Functionality | MASVS-CODE-3, MASVS-AUTH-1, MASVS-CRYPTO-1, MASVS-NETWORK-1 |
| MASWE-0048 | MASVS-CODE | Malicious Code Included in the App | MASVS-CODE-3 |
| MASWE-0049 | MASVS-CODE | Unsafe Dynamic Code Loading | MASVS-CODE-4 |
| MASWE-0050 | MASVS-CODE | Unsafe Handling of Untrusted Data | MASVS-CODE-4 |
| MASWE-0007 | MASVS-CRYPTO | Improper Encryption | MASVS-CRYPTO-1, MASVS-CRYPTO-2 |
| MASWE-0008 | MASVS-CRYPTO | Improper Hashing | MASVS-CRYPTO-1 |
| MASWE-0009 | MASVS-CRYPTO | Improper Use of Message Authentication Code (MAC) | MASVS-CRYPTO-1, MASVS-CRYPTO-2 |
| MASWE-0010 | MASVS-CRYPTO | Improper Generation of Cryptographic Signatures | MASVS-CRYPTO-1, MASVS-CRYPTO-2 |
| MASWE-0011 | MASVS-CRYPTO | Improper Verification of Cryptographic Signature | MASVS-CRYPTO-1 |
| MASWE-0012 | MASVS-CRYPTO | Improper Random Number Generation | MASVS-CRYPTO-1 |
| MASWE-0013 | MASVS-CRYPTO | Improper Cryptographic Key Generation | MASVS-CRYPTO-2 |
| MASWE-0014 | MASVS-CRYPTO | Improper Cryptographic Key Derivation | MASVS-CRYPTO-2 |
| MASWE-0015 | MASVS-CRYPTO | Cryptographic Key Rotation Not Implemented | MASVS-CRYPTO-2 |
| MASWE-0016 | MASVS-CRYPTO | Cryptographic Key Access Not Restricted | MASVS-CRYPTO-2, MASVS-AUTH-2, MASVS-AUTH-3 |
| MASWE-0017 | MASVS-CRYPTO | Device Secure Lock Not Enforced | MASVS-CRYPTO-2 |
| MASWE-0026 | MASVS-NETWORK | Network Traffic Not Encrypted | MASVS-NETWORK-1 |
| MASWE-0027 | MASVS-NETWORK | Insecure Certificate Validation | MASVS-NETWORK-1 |
| MASWE-0028 | MASVS-NETWORK | Insecure Identity Pinning | MASVS-NETWORK-2 |
| MASWE-0029 | MASVS-PLATFORM | Insecure Deep Links | MASVS-PLATFORM-1, MASVS-STORAGE-2, MASVS-CODE-4 |
| MASWE-0030 | MASVS-PLATFORM | Improper Use of the Clipboard | MASVS-PLATFORM-1, MASVS-STORAGE-2 |
| MASWE-0031 | MASVS-PLATFORM | Allowing Untrusted App Extensions | MASVS-PLATFORM-1, MASVS-STORAGE-2 |
| MASWE-0032 | MASVS-PLATFORM | Insecure Intents | MASVS-PLATFORM-1, MASVS-STORAGE-2 |
| MASWE-0033 | MASVS-PLATFORM | Sensitive Native Functionality Exposed in WebViews | MASVS-PLATFORM-2, MASVS-STORAGE-2 |
| MASWE-0034 | MASVS-PLATFORM | WebViews Allow Access to Local Resources with Untrusted Content | MASVS-PLATFORM-2, MASVS-STORAGE-2, MASVS-CODE-4 |
| MASWE-0035 | MASVS-PLATFORM | WebViews Loading Untrusted Content | MASVS-PLATFORM-2, MASVS-CODE-4 |
| MASWE-0036 | MASVS-PLATFORM | Unnecessary Exposure of Sensitive Data via the User Interface | MASVS-PLATFORM-3, MASVS-STORAGE-2 |
| MASWE-0037 | MASVS-PLATFORM | Unnecessary Exposure of Sensitive Data via Notifications | MASVS-PLATFORM-3, MASVS-STORAGE-2 |
| MASWE-0038 | MASVS-PLATFORM | Insufficient Protection of Sensitive Data from Screenshots or Screen Recordings | MASVS-PLATFORM-3, MASVS-STORAGE-2 |
| MASWE-0039 | MASVS-PLATFORM | App Vulnerable to Overlay Attacks | MASVS-PLATFORM-3, MASVS-CODE-1 |
| MASWE-0040 | MASVS-PLATFORM | Sensitive Data Leaked via Accessibility Services | MASVS-PLATFORM-3, MASVS-STORAGE-2 |
| MASWE-0066 | MASVS-PRIVACY | Inadequate Permission Management | MASVS-PRIVACY-1 |
| MASWE-0067 | MASVS-PRIVACY | Lack of Anonymization or Pseudonymisation Measures | MASVS-PRIVACY-2 |
| MASWE-0068 | MASVS-PRIVACY | Incorrect Use of Identifiers for User Tracking | MASVS-PRIVACY-2 |
| MASWE-0069 | MASVS-PRIVACY | Usage of Non-Privacy-Preserving Functionality | MASVS-PRIVACY-2 |
| MASWE-0070 | MASVS-PRIVACY | Inadequate Awareness for Privacy Relevant Actions | MASVS-PRIVACY-2 |
| MASWE-0071 | MASVS-PRIVACY | Inadequate Defaults for Privacy Relevant Actions | MASVS-PRIVACY-2 |
| MASWE-0072 | MASVS-PRIVACY | Inadequate Privacy Policy | MASVS-PRIVACY-3 |
| MASWE-0073 | MASVS-PRIVACY | Inadequate Data Collection Declarations | MASVS-PRIVACY-3, MASVS-PRIVACY-1 |
| MASWE-0074 | MASVS-PRIVACY | Inadequate Tracking Domains Declarations | MASVS-PRIVACY-3 |
| MASWE-0075 | MASVS-PRIVACY | Non-Reproducible Builds | MASVS-PRIVACY-3 |
| MASWE-0076 | MASVS-PRIVACY | Lack of Proper Data Management Controls | MASVS-PRIVACY-4 |
| MASWE-0077 | MASVS-PRIVACY | Inadequate Data Visibility Controls | MASVS-PRIVACY-4 |
| MASWE-0078 | MASVS-PRIVACY | Inadequate or Ambiguous User Consent Mechanisms | MASVS-PRIVACY-4 |
| MASWE-0051 | MASVS-RESILIENCE | Root/Jailbreak Detection Not Implemented | MASVS-RESILIENCE-1, MASVS-RESILIENCE-4 |
| MASWE-0052 | MASVS-RESILIENCE | App Virtualization Environment Detection Not Implemented | MASVS-RESILIENCE-1 |
| MASWE-0053 | MASVS-RESILIENCE | Emulated or Virtual Device Detection Not Implemented | MASVS-RESILIENCE-1, MASVS-RESILIENCE-4 |
| MASWE-0054 | MASVS-RESILIENCE | Device Attestation Not Implemented | MASVS-RESILIENCE-1 |
| MASWE-0055 | MASVS-RESILIENCE | Malware Detection Not Implemented | MASVS-RESILIENCE-2 |
| MASWE-0056 | MASVS-RESILIENCE | App Attestation Not Implemented | MASVS-RESILIENCE-2 |
| MASWE-0057 | MASVS-RESILIENCE | App Resources Integrity Not Verified | MASVS-RESILIENCE-2, MASVS-CODE-4 |
| MASWE-0058 | MASVS-RESILIENCE | Runtime Code Integrity Not Verified | MASVS-RESILIENCE-2 |
| MASWE-0059 | MASVS-RESILIENCE | Code Obfuscation Not Implemented | MASVS-RESILIENCE-3 |
| MASWE-0060 | MASVS-RESILIENCE | Resource Obfuscation Not Implemented | MASVS-RESILIENCE-3 |
| MASWE-0061 | MASVS-RESILIENCE | Debug Artifacts Not Removed | MASVS-RESILIENCE-3 |
| MASWE-0062 | MASVS-RESILIENCE | No Application-Level Payload Encryption | MASVS-RESILIENCE-3, MASVS-NETWORK-1 |
| MASWE-0063 | MASVS-RESILIENCE | Debug Mechanisms Not Disabled | MASVS-RESILIENCE-4, MASVS-PLATFORM-2 |
| MASWE-0064 | MASVS-RESILIENCE | Debugger Detection Not Implemented | MASVS-RESILIENCE-4 |
| MASWE-0065 | MASVS-RESILIENCE | Dynamic Analysis Tools Detection Not Implemented | MASVS-RESILIENCE-4 |
| MASWE-0001 | MASVS-STORAGE | Sensitive Data Stored Unencrypted in Private Storage | MASVS-STORAGE-1, MASVS-STORAGE-2, MASVS-CRYPTO-2 |
| MASWE-0002 | MASVS-STORAGE | Sensitive Data Stored Unencrypted Outside of Private Storage | MASVS-STORAGE-1, MASVS-STORAGE-2 |
| MASWE-0003 | MASVS-STORAGE | Cryptographic Keys Stored Outside of Platform Keystore | MASVS-STORAGE-1, MASVS-CRYPTO-2 |
| MASWE-0004 | MASVS-STORAGE | Sensitive Data Hardcoded in the App Package | MASVS-STORAGE-1 |
| MASWE-0005 | MASVS-STORAGE | Insertion of Sensitive Data into Logs | MASVS-STORAGE-2 |
| MASWE-0006 | MASVS-STORAGE | Sensitive Data Not Excluded From Backup | MASVS-STORAGE-2 |
<!-- catalog:end -->

Link for a weakness: `https://mas.owasp.org/MASWE/<Group>/<MASWE ID>/`, for example `https://mas.owasp.org/MASWE/MASVS-STORAGE/MASWE-0001/`. Use the Group column.

## Steps

1. **Extract findings.** For each one note the title, location, severity if given, and any MASTG or MASWE IDs already cited.
2. **Treat cited MASWE IDs as untrusted.** Sources written before August 2026 (including OWASP's `mobile-code-review` data) use the old numbering: the same ID can mean another weakness today, or no longer exist. Ignore a cited MASWE ID when you match; keep it only as `source cited: MASWE-XXXX` when it differs from your result.
3. **Match by meaning.** Pick the most specific weakness in the catalog for what the finding describes. Use the MASVS controls column to confirm the finding's control. Several IDs only when the finding covers distinct weaknesses. If nothing fits, write `No matching MASWE`; never force a match.
4. **Rate confidence.** High: the finding states what the weakness title says. Medium: inside the scope but the description is ambiguous. Low: best effort.

## Output

1. **Mapping table**: `#`, finding title, location, severity, MASWE ID(s), weakness title(s), confidence, notes (including `source cited: ...` when it differs). Unmapped findings appear here with `n/a` in the MASWE, weakness and confidence cells.
2. **Corrected IDs**: each cited MASWE ID that is missing from the catalog or whose catalog title does not describe the finding, with the ID you used instead.
3. **Unmapped findings**, with a short reason (for example a backend or server-side issue: the catalog covers app-side weaknesses only).
4. **Coverage**: findings and MASWE IDs per MASVS group (the catalog's Group column), plus the number of unmapped findings.
5. **Links**: one per MASWE ID used (none for rejected cited IDs).

When asked to add the result to a report, give the new MASWE column or lines for the user to paste; do not edit the report unless asked.
