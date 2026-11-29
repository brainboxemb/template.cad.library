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

`Finish work` never merges itself. It validates the matching PR/checks and
posts only the repository-owned `/merge` command.

## Recovery

If work was accidentally started while still on `main`, `dev` or `exp`,
do not manually reset or copy files around. Run:

```text
CAD Git: Recover work to issue
```

and enter the issue number.

The tool preserves tracked and untracked work in a recovery stash, updates the
normal development base (`dev`) by fast-forward only, creates the issue branch
from that current base, reapplies the work and removes the stash only after a
successful apply.

If applying the work is not clean, the tool stops and keeps the recovery stash
as a backup.

For a clean local branch that is merely behind its expected remote, run:

```text
CAD Git: Recover sync
```

It fetches and fast-forwards only. Ahead-only or divergent history, unresolved
conflicts and dirty short-lived work are refused instead of being merged,
rebased or reset automatically.

There is no normal recovery path using `reset --hard`, rebase or force-push.

## Codex entrypoint

A normal request can remain short:

> Work on issue #128. Read AGENTS.md, docs/plan.md, docs/cad-git.md and the
> relevant design/requirements first. Use the CAD Git tasks for
> status/start/focus/save/PR/finish. If the repository is in the wrong local
> state, use the recovery tasks instead of inventing raw destructive Git
> commands. Do not choose a merge method yourself.

## Template acceptance boundary

With recovery accepted, the local developer workflow is complete enough for a
single template `dev -> main` stable checkpoint. Only after stable template
`main` is green and the tool has a stable version/tag should Forge adopt the
same template pattern.
