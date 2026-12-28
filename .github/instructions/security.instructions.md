---
applyTo: "**"
description: Security rules for all files
---
- Do not read, print, or edit `.env`, `*.pem`, `*.key`, `id_rsa*`. `.env.example` is allowed.
- Do not paste tokens/passwords/keys anywhere, including examples and test data.
- Validate every external input (paths, repo slugs, API responses) before use.
- Do not add a dependency without stating name, version, and why in `impl-plan.md`.
