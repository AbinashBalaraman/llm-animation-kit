# Production scope and architecture audit

## Who is this for?

A host LLM designs a new 2D scene for an actual brief. A creator or a vision-capable host inspects its motion and decides whether to accept it. An editor then needs both an MP4 and enough original source to revise it. This is a local deterministic vector renderer and evidence pipeline, not a hosted prompt-to-video service, open-ended Python execution engine or substitute for audience testing.

## Trace from brief to delivery

| Boundary | What the original tool did well | What interrupted a real production | Decision on this branch |
|---|---|---|---|
| Installation and onboarding | Packaged fonts, schemas, Python SDK, plain JSON and an account-free doctor | The high-level producer lived under `scripts/`, excluded by the wheel's package finder. Installed users had to reconstruct many nested tool calls. | Install the production lifecycle beside the low-level CLI. The repository script delegates to it; there's no second renderer. |
| Staging, validation and camera | Shot-local clocks, immutable source, a writing contract, direct frame evaluation | Fixed landscape coordinates recurred in camera centers, evidence clipping and sheet generation. Rotating the encoder on its own would have accepted off-screen artwork. | Centralize bounded native artboards. A story selects landscape, square or portrait before composition; camera, evidence and export agree. |
| Revision and preview | Source hashes, optimistic revisions, render cache and workflow budgets | The old prepare script created a workflow/project every time. A second attempt after a render or preflight failure collided with the existing project; its run file wasn't saved until after preview. | Checkpoint intent before creating/rendering. Unchanged input resumes; a changed input needs explicit revise and preserves the original brief. Check current revision before reusing evidence. |
| Review | Coverage and temporal quality gates require cited frames | The shell user had to reverse-engineer the submission format and distinguish an old draft from the current preview. | Emit an unapproved draft bound to the exact preview and source. Only user/reviewer input can fill observations. Closed workflows aren't silently reopened. |
| Final delivery | FFmpeg already decodes its own stream; artifact hashes exist | The old finish script closed the workflow **before** incrementally copying outputs into a possibly occupied folder. Disk failure could leave a completed workflow and an incomplete deliverable. | Keep the verified final as a checkpoint, stage a complete package in the destination's parent, hash-check copied files, rename, then mark complete. Retry export without re-review or re-render. |

### Integrity boundaries

The SDK creates ordinary data. The schema and Tools validate it; the same Tools own project revisions, approval, render budgets and export authorization for CLI/MCP hosts. The new orchestrator manages lifecycle, not creative verdicts. Live workspace artifacts are not presentation files. The portable manifest covers every delivered payload except itself; it's an integrity manifest, **not a cryptographic signature**.

### Verification

The original 45 tests remain. Native-aspect regression cases exercise pixel-level camera coordinates, evidence beyond landscape limits and decoded preview/final dimensions. Lifecycle tests exercise reuse without new tool calls, failure before preview, repair on the same project, rejection and stale drafts, preserving unrelated/tampered outputs, injected disk-copy failure, verified export replay, preview frame repair, migration of an active old checkpoint and refusal to take over an unrelated project. A built wheel's console command was exercised outside the source tree.

### Deliberately not overhauled

- The agent still authors story, style and movement. A reviewer can misidentify drawn content; the kit doesn't claim perceptual scoring or independent playback assessment.
- Expanded node counts/duration are bounded. Synchronous CPU rendering, repeated snapshot/whole-frame integrity reads and per-file storage can be costly on long films. Next measure representative projects before adding queues or invalidation complexity.
- A fully killed writer may need manual stale-lock recovery. Export is a same-filesystem rename of a sibling staging directory, not a power-loss durability guarantee, distributed transaction, or remote publish.
- No new music, voice, 3D, asset downloader, automatic editor or deploy integration. Windows behavior should be validated by the existing CI matrix, not inferred from a Linux-only run.

## Primary references used

- [YouTube aspect-ratio guidance](https://support.google.com/youtube/answer/6375112) and [Shorts formats](https://support.google.com/youtube/answer/15424877): output native aspect rather than composing black bars.
- [Python Packaging: entry points](https://packaging.python.org/en/latest/specifications/entry-points/): expose the high-level workflow through the installed console command.
- [Python: rename semantics](https://docs.python.org/3/library/os.html#os.rename) and [temporary directories](https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryDirectory): stage and rename in one filesystem, handle existing destinations explicitly.
