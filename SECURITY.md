# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | ✅ Active development |

## Reporting a Vulnerability

Content Gate validates AI-generated brand content and operates on structured YAML data.
It does not handle authentication, user data, or network requests.

If you discover a security issue:

1. **Do not** open a public issue
2. Email the maintainer directly or open a [GitHub Security Advisory](https://github.com/laojinpassion/content-gate/security/advisories)
3. Expect acknowledgment within 48 hours

## Scope

- YAML injection via brand data files
- Path traversal in file operations
- Unsafe deserialization

## Out of Scope

- AI model hallucinations (handled by the validation pipeline itself)
- Third-party API keys or credentials
