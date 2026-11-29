# Local CAD Git workflow

This template is the first Forge/library-style consumer of
`tool.cad.git-project`.

The goal is that normal local development does not require the user or Codex to
remember the repository's Git sequence.

## What to open

Open the complete repository root in VS Code.

Keep the Explorer, Source Control view, Codex panel and integrated terminal
available. Do not open only `cadlib/`, `modules/` or a model subdirectory as
the workspace root.

## First use

Run the VS Code task:

```text
CAD Git: Status
```

or from the integrated terminal:

```powershell
python scripts/cad-git.py status
```

The launcher creates a repository-local cached virtual environment below
`.cache/cad-git/` on first use and installs the exact pinned
`tool.cad.git-project` revision. Later calls reuse that environment.

Nothing needs to be installed globally.

## Start normal issue work

From a clean permanent branch, run:

```text
CAD Git: Start issue
```

and enter the GitHub issue number.

The current tool slice:

- reads `cad-git.toml`;
- uses `dev` as the normal base;
- treats `main`, `dev` and `exp` as permanent source lanes;
- updates the base only by fast-forward;
- creates `issue/<number>`;
- refuses dirty or already short-lived starting states;
- reports stale `build.yml` focus instead of activating it.

It does **not** yet edit `build.yml`, commit/push work, create a PR or request
`/merge`. Those are later command slices with separate safety contracts.

## Codex entrypoint

A normal request can be short:

> Work on issue #124. Read AGENTS.md and the repository plan/design/manual.
> Run the CAD Git status task first and use the CAD Git start task if a new
> issue branch is required. Do not choose a merge method yourself.

The repository remains the context source; a long copied chat transcript is not
required.

## Template acceptance boundary

This repository proves the library-class integration before Forge consumes it:

- pinned local tool bootstrap;
- `cad-git.toml` branch policy;
- VS Code task surface;
- `main/dev/exp` behavior;
- stale `build.yml` handling;
- real temporary-Git integration tests.

Only after this integration is accepted should the same pattern be adopted in
`lib.py.solidcraft.forge`.

Mutating focused selection is intentionally deferred until
`tool.cad.git-project` has an explicit, tested `focus` contract.
