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

Run:

```text
CAD Git: Status
```

The repo-local launcher creates a cached virtual environment below
`.cache/cad-git/` and installs the exact pinned tool revision. Nothing needs
to be installed globally.

## Normal issue flow

Start:

```text
CAD Git: Start issue
```

Set the smallest correct selection using one of the `CAD Git: Focus ...`
tasks, or combine focus flags in the integrated terminal/Codex.

After editing and running the relevant tests, save the work with:

```text
CAD Git: Save work
```

and enter the commit message.

The save operation:

- works only on a short-lived branch;
- lists the changed paths before committing;
- rejects unresolved conflicts;
- rejects visible paths under configured generated/cache prefixes;
- creates a normal commit;
- pushes normally and sets the upstream when needed;
- never force-pushes or rewrites history.

If the commit succeeded but the network push failed, invoking save again can
retry publishing the already-local commit.

The template currently forbids visible save candidates under:

```text
build/
.cache/
```

Ignored files remain ignored by normal Git behavior. `build.yml` is source
selection and is not the same as the generated `build/` directory.

## What is not automated yet

The tool does **not** yet:

- open/update a pull request;
- request `/merge`;
- recover common Git mistakes.

Those are later command slices with separate safety contracts.

## Codex entrypoint

A normal request can be short:

> Work on issue #126. Read AGENTS.md and the repository plan/design/manual.
> Run CAD Git: Status first. Use CAD Git: Start issue when needed, set the
> smallest correct focus, implement/test the work, then use CAD Git: Save work.
> Do not choose a merge method yourself.

The repository remains the context source; a long copied chat transcript is not
required.

## Template acceptance boundary

The complete workflow remains on template `dev` while additional command
slices are proven. Only after PR/finish/recovery are accepted is the workflow
promoted once to stable template `main` and then adopted in Forge.
