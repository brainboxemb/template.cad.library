# Handoff

Use this repository as the Forge/library infrastructure template. Current work
is focused on completing and stabilizing the local VS Code + Codex developer
workflow before Forge adoption.

Copyable handoff message:

```text
You are continuing work on brainboxemb/template.cad.library.

This repository is the infrastructure/acceptance owner for Forge/library-style
CAD repositories. Do not make Forge the first consumer of a reusable repository
infrastructure change.

Start by reading AGENTS.md, docs/plan.md and docs/cad-git.md. Also inspect the
current issues, pull requests, dev/main/exp heads and build.yml before changing
anything.

Current local developer workflow:
- CAD Git: Status
- CAD Git: Start issue
- CAD Git: Focus module/library/library-test/model/API probe
- CAD Git: Save work
- CAD Git: Open/update PR
- CAD Git: Finish work
- CAD Git: Recover sync
- CAD Git: Recover work to issue

The repo-local scripts/cad-git.py launcher installs the exact pinned
tool.cad.git-project revision into .cache/cad-git/. Git-only commands use
Python+Git; PR/finish additionally require the authenticated official GitHub CLI
(gh).

Safety contract:
- normal issue work starts from current dev;
- main/dev/exp are permanent lanes;
- permanent branch updates are fast-forward only;
- focused build.yml is written through the explicit cad-library-v1 adapter;
- save uses normal commit/push and never force-pushes;
- finish never chooses/performs a merge and only posts /merge after green
  checks;
- recovery preserves accidental tracked/untracked permanent-branch work and
  refuses conflicts/divergence instead of resetting/rebasing.

Current checkpoint:
1. status/start/focus/save/pr/finish are already accepted on dev;
2. issue #128 proves recovery plus this refreshed handoff;
3. after #128 is green and merged, make one dev -> main template checkpoint
   through the existing /merge policy;
4. pin a stable tagged/released tool.cad.git-project version in the template;
5. re-qualify stable template main;
6. only then adopt the same stable template pattern in
   brainboxemb/lib.py.solidcraft.forge.

Keep current product/library-template workstreams in docs/plan.md intact; this
developer-workflow stream is additional infrastructure work, not a replacement
for them.
```
