# Security Policy

## Supported Versions

SparshAI is currently a prototype. Security fixes are intended for the
latest repository version; older snapshots may not receive updates.

  Version                     Supported
  --------------------------- --------------
  Latest repository version   Yes
  Older snapshots             No guarantee

## Reporting a Vulnerability

Please do not report security vulnerabilities in public GitHub issues,
discussions or pull requests.

Instead, use GitHub's **Report a vulnerability** feature in the
repository's Security tab, if enabled. If private vulnerability
reporting is unavailable, contact the repository maintainer privately
through a verified contact address published in the repository profile.

Include: - A description of the vulnerability and its potential
impact. - Steps to reproduce it or a proof of concept. - Affected files,
endpoints or versions. - Any suggested mitigation, if known.

Please allow maintainers reasonable time to investigate and prepare a
fix before publicly disclosing the issue.

## Security Notes for Contributors and Users

-   Keep `OPENAI_API_KEY` and all other credentials on the backend.
-   Never commit `.env` files, API keys, tokens or private user data.
-   Do not put secrets in frontend variables such as `NEXT_PUBLIC_*`.
-   Treat uploaded images and model responses as untrusted input.
-   Do not expose sensitive logs when opening issues.
-   The prototype is not a certified safety-critical or production
    system.
