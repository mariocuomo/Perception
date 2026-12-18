# Repository safeguards

## What the repository files enforce

- **Static contribution validation** checks package metadata and runs validator
  tests, and rejects malformed proposed access policies. It does not execute or
  certify each contribution.
- **Contributor folder scope** compares every PR's changed paths against the
  PR author's assignment in the base branch's
  [access policy](../.github/contributor-access.json). Additions, deletions, and
  both sides of renames are checked. Matching is case-sensitive for paths and
  case-insensitive for GitHub logins.
- **Dependency review** rejects newly introduced known high/critical dependency
  vulnerabilities for supported dependency manifests. It requires the GitHub
  dependency graph and dependency review availability for this repository.
- Dependabot proposes weekly GitHub Actions updates.
- The optional local pre-commit hook runs package validation, validator tests,
  and staged whitespace checks. It is not a security boundary or secret scanner.

## Assign access later

The policy intentionally ships with **no assignments**. The folder-scope check
fails for every unassigned author, including bots. Configure this policy before
making that check mandatory. CODEOWNERS remains unchanged until owners are chosen.

Example policy (replace the illustrative logins with actual GitHub accounts):

```json
{
  "maintainers": ["example-maintainer"],
  "contributors": {
    "example-contributor": ["connectors/mycustom/"]
  }
}
```

Maintainers have repository-wide PR scope, but still need normal review and all
other required checks. Contributors get only their listed directory prefixes.
Use literal repository-relative paths with `/` separators and a trailing `/`;
wildcards and traversal are not allowed. Do not assign contributors broad
ancestors such as `tools/`; keep assignments to contribution folders.
Repository control directories and their ancestors cannot be assigned.
Only maintainers should change access policy, CI, hooks, and validator tooling.

The scope workflow uses `pull_request_target` only to run **trusted base-branch
code and policy** with read-only permissions. It fetches PR objects to inspect
paths but never checks out or executes PR code. Do not add PR-supplied scripts,
dependencies, local actions, or privileged credentials to this workflow.
Policy changes in a PR do not grant that same PR additional permissions.

## Administrator setup checklist

Repository files alone cannot activate GitHub settings. An administrator must:

1. Review and land these safeguards through the existing maintainer process.
   The trusted folder-scope workflow starts protecting subsequent PRs once
   present on the default branch.
2. Populate the access policy, including trusted maintainers and any required
   automation accounts. Give outside contributors no upstream write access;
   they contribute from forks. Do not grant bots repository-wide scope unless needed.
3. Configure an active ruleset for `main` under **Settings > Rules > Rulesets**:
   require pull requests, at least one approval, dismissal of stale approvals,
   approval of the most recent reviewable push, and resolved conversations.
   Block force pushes and deletion. Keep bypass permissions tightly restricted.
4. Require the exact status checks **Static contribution validation**,
   **Contributor folder scope**, and **Dependency review**, choosing the expected
   GitHub Actions source where available. Require branches to be up to date.
   Run the workflows first so GitHub can discover these check names.
5. Once owners are selected, populate [CODEOWNERS](../.github/CODEOWNERS) with a
   catch-all maintainer team and appropriate contribution owners. Require
   code-owner approval, especially for `.github/`, `tools/validation/`, and
   `.githooks/`. CODEOWNERS comments alone enforce nothing.
6. Under **Settings > Code security**, enable secret scanning and push
   protection where available, dependency graph, Dependabot alerts and security
   updates. Confirm CLA enforcement. Resolve unavailable features with the
   organization administrator rather than treating missing scans as passing.
7. Keep workflow permissions read-only by default and do not send secrets or
   write tokens to fork PR workflows. Require approval for outside contributor
   workflow runs as appropriate to organization policy.
8. Use a separate, manually approved environment for live-tenant tests, with
   dedicated test resources, minimal permissions, and sanitized evidence.
   Do not execute untrusted PR code using production/customer credentials.

Add language-specific lint, formatting, build, and offline test jobs as languages
are introduced, and make their checks required. Do not assume metadata validation
or dependency review covers those checks or complete source-code security analysis.

## Verify before enabling enforcement

Open a test PR from an assigned contributor that changes only their folder:
scope should pass. Then test an out-of-folder addition, deletion, rename, and
access-policy modification: scope must fail. An unassigned author must also fail.
Confirm the ruleset blocks merging failed or unreviewed PRs and direct pushes.

Folder scope is a **merge restriction**, not a Git folder permission or an upload
filter. Contributors can change other files in their forks. GitHub push
protection blocks supported detected secrets, not every sensitive value. Never
upload customer data, credentials, or real investigation output.
