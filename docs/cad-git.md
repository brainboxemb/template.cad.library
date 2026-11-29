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

The tool:

- reads `cad-git.toml`;
- uses `dev` as the normal base;
- treats `main`, `dev` and `exp` as permanent source lanes;
- updates the base only by fast-forward;
- creates `issue/<number>`;
- refuses dirty or already short-lived starting states;
- reports stale `build.yml` focus instead of activating it.

## Set focused build selection

After starting the work branch, use one of:

```text
CAD Git: Focus module
CAD Git: Focus library
CAD Git: Focus library test
CAD Git: Focus model
CAD Git: Focus API probe
```

The CLI equivalents are, for example:

```powershell
python scripts/cad-git.py focus --module developer-workflow
python scripts/cad-git.py focus --library-test test_import.py
python scripts/cad-git.py focus --model simple-box
```

For multiple selection axes, use the terminal/Codex and combine flags in one
command.

The `cad-library-v1` adapter writes the complete known `build.yml` schema.
It validates selected module/model/API-probe ids and library-test paths against
the repository. A selected library test automatically enables the library.

It refuses:

- `main`, `dev` and `exp`;
- an empty selection;
- unknown selected owners/test paths;
- replacing a `build.yml` that already has local changes.

This avoids accidentally activating stale selections by editing only the old
`branch:` marker.

## What is not automated yet

The tool does **not** yet:

- commit/push work;
- open/update a pull request;
- request `/merge`;
- recover common Git mistakes.

Those are later command slices with separate safety contracts.

## Codex entrypoint

A normal request can be short:

> Work on issue #125. Read AGENTS.md and the repository plan/design/manual.
> Run CAD Git: Status first. Use CAD Git: Start issue when a new work branch is
> required, then set the smallest correct focus selection. Do not choose a merge
> method yourself.

The repository remains the context source; a long copied chat transcript is not
required.

## Template acceptance boundary

This repository proves the library-class integration before Forge consumes it:

- pinned local tool bootstrap;
- `cad-git.toml` branch/focus policy;
- VS Code task surface;
- `main/dev/exp` behavior;
- safe complete `build.yml` focus replacement;
- real temporary-Git integration tests.

The complete workflow remains on template `dev` while additional command
slices are proven. Only after the local workflow is sufficiently complete is it
promoted once to stable template `main` and then adopted in Forge.
