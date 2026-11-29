# Local CAD Git workflow

This template is the first Forge/library-style consumer of
`tool.cad.git-project`.

## What to open

Open the complete repository root in VS Code. Keep Explorer, Source Control,
Codex and the integrated terminal available.

The repo-local launcher installs the exact pinned tool revision into
`.cache/cad-git/`; no global Python package install is required.

## Additional GitHub prerequisite

The Git-only workflow needs Python and Git.

For `CAD Git: Open/update PR` and `CAD Git: Finish work`, install the
official GitHub CLI and authenticate it once:

```text
gh auth login
```

## Normal flow

```text
CAD Git: Status
CAD Git: Start issue
CAD Git: Focus ...
# implement and test
CAD Git: Save work
CAD Git: Open/update PR
# CI runs
CAD Git: Finish work
```

`Open/update PR` only works when the issue branch is clean and completely
pushed. It derives the issue number from `issue/<number>`, uses the issue
title, targets `dev`, and links the issue with `Closes #N`.

`Finish work` requires the same clean synchronized branch, an open matching
PR, no merge conflict and only green/skipped checks. It then posts exactly:

```text
/merge
```

The tool stops there. It never calls a merge action or chooses squash/merge
commit/rebase. The repository's existing merge-policy workflow remains the only
integration owner.

If checks are pending or failing, finish refuses; rerun it after CI is green.

## Codex entrypoint

A normal request can remain short:

> Work on issue #127. Read AGENTS.md and the current repository docs. Use the
> CAD Git tasks for status/start/focus/save/PR/finish. Do not choose a merge
> method yourself.

## Template acceptance boundary

The complete workflow remains on template `dev` while recovery is still being
proved. After that, the developer workflow is promoted once from template
`dev` to stable `main`, and only then adopted in Forge.
