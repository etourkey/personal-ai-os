# Security Policy

Personal AI OS is a local-first, single-user application. Protecting people's private memories, identity, goals and model credentials is central to the project.

## Supported versions

| Version | Security fixes |
| --- | --- |
| Current `main` branch | Considered |
| Older snapshots and forks | Not actively maintained by this repository |

The project is under active development and has no guaranteed patch or response SLA.

## Report a vulnerability

Please do not open a public issue containing a vulnerability, exploit, credentials, personal state files, or sensitive logs.

1. Visit the repository's [Security page](https://github.com/kiranjoyalwaye-cpu/personal-ai-os/security).
2. If private vulnerability reporting is available, choose **Report a vulnerability** to start a private report with the maintainer.
3. If private reporting is unavailable, contact the [repository maintainer](https://github.com/kiranjoyalwaye-cpu) through a publicly listed private contact method. If none is listed, open an issue asking for a private reporting channel without sharing vulnerability details.

Include the affected commit or version, environment, impact, prerequisites, a minimal safe reproduction using synthetic data, and possible fixes if known. Remove tokens, API keys, identifying data and private paths. Give the maintainer a reasonable opportunity to investigate and coordinate disclosure; do not test against other people's systems or data.

The maintainer will review reports as capacity allows and coordinate a fix and disclosure when possible.

## Security boundaries

- Keep the HTTP service bound to loopback (`127.0.0.1`). The current service has no multi-user authentication and is not intended for direct network exposure.
- The data directory contains unencrypted personal state, snapshots and historical audit/proposal data. Keep it on trusted, appropriately protected storage; backups may contain sensitive data.
- Model and browser speech services can be external. Model requests and inclusion of saved context require explicit opt-in; speech recognition depends on browser permission and service behavior.
- Local file previews are session-only; never add upload or execution features without a clear consent model.
- Treat text from models, memory, files and other sources as untrusted data. Agents cannot authorize their own writes or execute arbitrary code.
- Use synthetic records and mock model providers for testing. Never commit `.env`, credentials, or personal state.

This policy does not promise a bug bounty, production-grade security certification or unrestricted permission to test third-party infrastructure.
