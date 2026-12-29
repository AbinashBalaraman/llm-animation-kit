# Fresh authored production smoke test — 29 December 2026

This is a real installed-CLI exercise of the production candidate, not a result from a runtime preset, a blind held-out benchmark, a human audience test, or an independent visual rating. A coding LLM created an original, short narrative from a newly chosen brief and reviewed its own rendered frames.

## Test boundary

- Feature source: `eaa17e57714ca38bd9b6fa9754e380fac0257a75`, installed as a wheel, not run from the checkout. Python 3.12.16, Pillow 12.3.0, imageio-ffmpeg 0.6.0 / FFmpeg 7.0.2.
- Brief: a five-second silent portrait animation of a little delivery robot waiting beside a marked crossing, the signal changing red to green, then the robot rolling to the other side and stopping.
- The original artwork, brief requirements, prose, six answers, causal beats, shot script and self-review were authored with the production SDK. The revised authoring script is [in the evals directory](../evals/create_little_delivery.py), outside the runtime, and is not loaded by production retrieval.
- After inspecting actual preview frames, revision 1 raised the signal pole to avoid overlapping the robot's antenna on arrival and matched wheel rotation to translational timing. Same original brief, same project, same bounded workflow.

## Actual user-entry checks

| Check | Result |
| --- | --- |
| Install exact candidate wheel; `animation-kit doctor` | PASS; packaged fonts, encoder and authored2d backend available. |
| `production prepare` of a new authored JSON | PASS; revision 0 produced real native portrait frames, preview and unapproved draft. |
| `production revise` on the same run | PASS; revision 1 replaced the scene and produced fresh bound draft and preview. |
| Repeat prepare with unchanged revision 1 scene | PASS; same preview job and draft returned. |
| Finish with the old revision 0 draft | PASS; rejected with `stale_review`; destination not created. |
| Inspect real current frame PNGs and contact sheet | PASS for the author-declared three requirements and five review dimensions. Not a normal-speed or independent review. |
| Submit explicit current review and finish | PASS; local export and workflow completed at revision 1 with 12 calls and five render attempts. |
| Independent file-level hash check and ffprobe decode | PASS; all six delivered payloads matched their manifest, MP4 counted 120 video frames at 720×1280 and 24fps. |

### Observations from the revised preview

At frames 12 and 37, the parcel robot is parked on the left and the upper red lamp is lit. Red switches off at frame 38 as lower green turns on; the robot is still parked at frames 42 and 48. The visible wheel spokes turn and the body progresses across the stripes at frames 64, 68 and 73. At 90 it reaches the right curb; at 98 and 110 the robot remains parked on the right pavement with its parcel and green lamp unchanged. The raised signal pole leaves space above the aerial. The scene is simple, silent, one uncut view with no traffic interactions, not professional-quality or full playback-reviewed animation.

### Artifact readback (one observed run)

- Current scene canonical SHA-256: `9d65cdd9e470e2780094a77850c43e3384454832e9757e1c0f0d214a5c5887b2`.
- Native preview 360×640 / 24fps / 120 decoded frames. MP4 SHA-256: `1bf91ae058014641049a72c15b18fad059ad66733e3de6cfc62b5c0b97ca34e8`.
- Native final 720×1280 / 24fps / 120 decoded frames. MP4 SHA-256: `fb9f8035f75cce6e0e19e3532b9f8f1569a471bd73395c98f1849ae0b5ee0751`.
- The manifest's review scope is `sampled_frames`, not `playback`. Delivered video, contact sheet, editable scene, review JSON, direction JSON and story Markdown checksums all matched; the final package remained local and was not published. The hashes identify these observed artifacts, not portable golden hashes across encoders/platforms.

## Repeat with a fresh preview and review

From a new environment with the kit installed, use the SDK authoring study rather than a library preset:

```sh
python evals/create_little_delivery.py little-delivery.json
animation-kit production prepare --scene little-delivery.json --project little-delivery --workspace studio
animation-kit production status --run studio/little-delivery/production-run.json
```

Inspect the actual current preview, complete the newly generated review draft yourself, and use the documented finish/export commands in [Production](PRODUCTION.md). No accepted review is bundled in the script. For a real generalization evaluation choose a new brief after freezing the kit, use the same resource limits across conditions, and engage an independent reviewer.

## Follow-through after the smoke

The installed candidate's tool descriptions inherited hardcoded landscape dimensions even when native portrait/square rendering worked. The review branch updates the v2 catalog generator and generated data together, makes the top-level legacy profiles explicitly default landscape, and adds a native-format discovery regression. The wheel metadata also moves deprecated setuptools `tool.setuptools.license-files` to standardized `project.license-files`, resolving a real build warning and retaining GPL, CC0 and third-party notice files in the rebuilt wheel. This changes neither the renderer nor the approval gate.

Fresh verification: the original feature checkout passed all 55 tests; the revised source passed all 56 (including native-format discovery) on Python 3.12.16 / Linux. The real encode/decode tests passed, though the dependency's frame reader emitted subprocess-stream ResourceWarnings. The rebuilt wheel (`6c86b744a852686983f2f19399983c93d919e2f9a157751b434a3932c7ef660c` for this local build) completed without the former license-files warning, contains all three expected license/notice files, and installed successfully from that wheel without an index. Its installed CLI reported the corrected native-format metadata, reopened the completed revision-1 run and repeat-exported into the identical delivery without error. Its Windows/Linux CI matrix is a separate gate on the new review commit.
