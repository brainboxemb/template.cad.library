# Repository plan

This file contains only unfinished work.

## Developer workflow checkpoint

The local `cad-git` workflow is qualified on `dev`, but `main` and `dev`
currently diverge.

Before a stable developer-workflow checkpoint:

1. synchronize stable `main` history back into `dev` through the repository's
   existing reviewed permanent-branch policy;
2. verify `dev` is green after that synchronization;
3. publish a stable `tool.cad.git-project` version and replace the temporary
   SHA pin in this template;
4. qualify that stable pin on `dev`;
5. integrate `dev -> main` through the existing `/merge` policy;
6. only after stable template `main` is green, adopt the workflow in
   `brainboxemb/lib.py.solidcraft.forge`.

Do not bypass the `main -> dev` synchronization while the permanent branches
are divergent.

## #106 — explicit API-probe runs and isolated publication

Add explicit API-probe runs against requested source lanes without changing
source configuration. Probe publication must remain isolated from model
publication and preserve unselected probe/model evidence.

## #95 — latest PR-specific central CI in merge policy

Make merge policy validate the newest central pull-request CI run for the exact
current PR/head, while remaining fail-closed for missing, pending or failed
qualification.

## #90 — reviewed conflict recovery for permanent branch merges

Restore the reviewed `/merge-resolved` contract for genuinely conflicted
permanent-branch integrations. Normal `/merge` remains unchanged.

## #62 — avoid full model qualification for history-only main -> dev sync

Use a lightweight path only when synchronized stable history is already
qualified and contains no product/source/model delta that requires normal
qualification. Fail closed otherwise.
