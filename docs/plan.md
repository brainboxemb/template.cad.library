# Repository plan

This file contains only unfinished work.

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
