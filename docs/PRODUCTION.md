# Run an authored production

For an agent or creator already holding a story JSON, the installed `animation-kit production` command is the shortest path to a reviewable MP4. It needs no account or LLM key. The renderer does **not** invent an animation from a single sentence: first author the original script, plan, shapes, poses and shots (see the [authoring guide](../agent-kit/code-animation/references/authoring.md)). The repository includes `scripts/create_alignment.py` as a worked portrait example, not a default production template.

## Prepare and inspect

```sh
animation-kit production prepare --scene my-story.json --project my-film --workspace studio
animation-kit production status --run studio/my-film/production-run.json
```

Use a new project name for a different brief. The JSON response contains paths to the preview, storyboard, run, and review draft. Repeating prepare with unchanged source resumes that run; it does not replace your draft. An active legacy v0.3 preview can be adopted by preparing its exact scene with the original workspace and project ID.

Watch the MP4 and/or inspect individual frame PNGs next to it. Copy the draft to a working review file. Leave its `source` object intact: it binds the project, revision, scene digest, job and reviewed video digest. Fill `review` with your own observations, global frame numbers, name of reviewer type (`human` or `model`), verdict, and truthful playback scope. The generated draft starts unreviewed with no filled observations; it cannot authorize export. See the [review requirements](../agent-kit/code-animation/references/review.md).

## Finish, repair or recover

```sh
animation-kit production finish --run studio/my-film/production-run.json --review filled.json --output releases/my-film
# Rejected or unclear? Edit the source and prepare the same project again:
animation-kit production revise --run studio/my-film/production-run.json --scene revised.json
# If the final render succeeded but a delivery failed:
animation-kit production export --run studio/my-film/production-run.json --output releases/my-film-retry
```

A rejection is recorded but nothing is delivered. A source revision invalidates the old draft and verdict. Reinspect the new preview. If encoding fails, retry prepare with the same authored scene. Interrupted operations still count toward the original bounded workflow budgets; this is not an unlimited retry loop.

Choose a **new directory outside the live workspace** for each delivery. The producer stages video, image sheet, editable JSON, writing plan, Markdown story, review and a SHA-256 manifest in the destination's parent. Verified files become visible together. An identical export is reusable; a partial folder, unrelated file, symlink or user-edited delivery is refused rather than overwritten. Completion means the verified directory exists, not merely that an encoder returned success. No GitHub/hosting/YouTube action occurs.

The run is local; don't move/edit it or copy it between computers. Distribute the exported directory instead. Concurrent commands on one project are refused. A process killed while holding a lock can leave its PID lock; confirm the process has really stopped before removing that project's stale lock. An exhausted budget, disk space limit or missing encoder still needs intervention.
