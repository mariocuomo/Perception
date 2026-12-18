# Contributing

Contribute reusable integrations and extensions built using Perception APIs.
Content is community-provided and separate from the Perception product.

Contributions follow this repository's [MIT license](LICENSE), the Contributor
License Agreement process described in [README.md](README.md), and the
[Code of Conduct](CODE_OF_CONDUCT.md).

## Submit a contribution

1. Fork the repository and create a branch for one contribution.
2. Copy `templates\contribution` into the appropriate content category using a
   descriptive hyphen-separated folder name. Use lowercase except under `API`,
   where product casing is allowed, such as `API\Insomnia-collection`. Keep the
   manifest's `name` lowercase.
3. Replace the template README and manifest with accurate documentation and
   metadata. Include the actual source or deployment artifacts.
4. Include sanitized examples and focused tests where applicable. Do not include
   passwords, tokens, private tenant data, or real customer output.
5. Run the local checks below and submit a pull request using its template.
6. Address validation failures, CLA checks, and maintainer feedback. A maintainer
   approves and merges accepted content; passing static checks is not approval.

## Required documentation

Every contribution must explain its purpose, prerequisites, required permissions,
inputs, deployment or setup, usage, expected results, cost implications, and cleanup.
Distinguish Graph authentication from direct Perception API authentication.

Document and test runtime input validation appropriate to the contribution:
metadata checks alone do not validate URLs, tenant authorization, or deployment
parameters supplied by a user.

Use [manifest conventions](docs/contribution-validation.md) and
[deployment guidance](docs/deployment-guide.md). Browse categories in
[getting started](docs/getting-started.md).

## Local checks

Python 3.10 or newer is required; no additional packages are needed.

```powershell
python -B tools\validation\validate.py
python -B tools\validation\check_scope.py --validate-policy
python -B -m unittest discover -s tools\validation -p "test_*.py"
git diff --check
```

Optionally enable the supplied local pre-commit hook (requires Python on PATH):

```powershell
git config core.hooksPath .githooks
```

On Linux or macOS, also run `chmod +x .githooks/pre-commit`.

The hook checks working-tree package content and runs the validator tests; it
does not validate only staged content. Stage the tested files before committing.
Hooks are optional and bypassable; required GitHub checks enforce merge policy.
The hook does not scan for secrets. Only commit sanitized examples; use
`.env.example` with empty placeholders, never real credentials.

Keep each contribution's source, dependency manifests, lockfiles where supported,
and focused tests together in its own folder. Add appropriate formatting, linting,
and offline test jobs for any new language or runtime; the repository validator
is not a substitute for testing contributed code.

Contributors use forks and pull requests. A maintainer must assign your GitHub
login to the permitted folders before the folder-scope check can pass. See
[repository safeguards](docs/repository-safeguards.md).

## Maintainer configuration

Assign real reviewers in `.github\CODEOWNERS` and configure branch protection to
require their approval and the validation check. Confirm CLA enforcement and
enable secret scanning. CODEOWNERS comments alone enforce nothing.

Follow the [administrator setup checklist](docs/repository-safeguards.md) to
activate required checks, folder assignments, and repository protections.

Follow [SECURITY.md](SECURITY.md) for private vulnerability reporting and
[SUPPORT.md](SUPPORT.md) for support guidance.
