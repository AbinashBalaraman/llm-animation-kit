# Author new artwork and motion

Use `animation_kit.authoring` in a local Python script to construct a `kit.story/2.0` document. You supply the script adaptation, artwork, shots and timing. `save(document, path)` validates and writes portable JSON; CLI and MCP consume the same document.

```python
from animation_kit.authoring import *

doc = story(original_user_prompt, [
    ("subject", "Describe the subject's identifying visible features"),
    ("event", "Describe the requested visible action and its outcome"),
], title="Your title")
# First write and self-review a direction plan; validate it with plan_story.
doc['direction'] = your_written_plan
# Add your own assets, shots, beats and optional audio cues matching that plan.
# Set doc['frames'] to the final shot's end, then save(doc, 'story.json').
```

There is deliberately no default artwork. The blank scaffold is not a completed scene.

## Drawing vocabulary

`ellipse(id, rx, ry, fill, **props)` is centred on its local origin. `rect(id, width, height, fill, **props)` extends right/down from its origin; optional `radius` rounds corners. `polygon(id, points, fill, **props)` accepts arbitrary geometry. `path(id, commands, fill=None, **props)` supports M/L/Q/C/Z commands with numeric coordinates; each subpath begins with M. Filled subpaths are painted individually, without even-odd holes.

`text(id, content, x, y, size=32, fill='#172f43', **props)` uses packaged fonts `sans` or `display`. Text is vertically centred; `align` is `left`, `center` (default), or `right`. Split multiline copy into individually positioned text nodes. Render text to check fit. Use concise, legible copy.

Every node can use `x`, `y`, `rotation` in degrees, `scale_x`, `scale_y`, `opacity`, `fill`, `stroke`, `stroke_width`. `group(id, *children, **props)` creates a local coordinate system. Put its origin at a joint for rotation. Later nodes cover earlier ones. Opacity is inherited per paint rather than offscreen group compositing. Negative scale mirrors an illustration. Shapes and text use their own paint properties; group paint is not inherited.

Pick the artboard before blocking: landscape 960×540, portrait 540×960 or square 540×540. Use `story(..., format="portrait")` or set the optional top-level `format` in JSON. Omitting it preserves landscape. Positions are design pixels, not output pixels. An omitted camera shows the entire artboard; an explicit camera centers its world (x,y) on the artboard. Camera fields may be animated. Recompose existing artwork rather than switching format and assuming it still fits.

## Reusable artwork and poses

An asset is `{'id':'your_asset', 'description':'what you drew', 'nodes':[...]}`. Assets hold static geometry; instances in shots provide motion. An asset can contain groups but not nested instances. Node IDs are unique within an asset or shot.

```python
actor = instance('actor', 'your_asset', x=480, y=400,
    overrides={'your_joint_id': {'rotation': track((0, 0), (18, -35), (30, 0))}})
```

Overrides target an original node ID anywhere inside that asset, changing transforms/paint for that instance only. Geometry remains editable in the asset definition. Author new shapes and joints as needed; there is no finite list of character types or gestures.

## Clocks and keyframes

Integer frames use 24, 30 or 60 fps. Shots cover `[0, frames)` exactly. **Tracks use local shot frames. Beats and audio cues use global frames.** `track((0, value), (12, next_value), ...)` holds before its first and after its last key. Keys strictly increase. A key at shot duration is a legal endpoint but is not rendered.

The destination key controls interpolation: `track((0,0), (20,100,'out_cubic'))`. Available easings: `linear`, `hold`, `smooth`, `in_cubic`, `out_cubic`, `out_back`. `hold` switches at the destination frame. Add anticipation and settling for a reason, rather than bouncing every object.

`shot(id, start, end, purpose, background, *nodes, camera=...)` builds a shot. `beat(id, shot_id, global_frame, description, requirement_ids, node_ids)` records where drawing demonstrates a requirement. Cite shot nodes/instances, not just text. This is a review plan, not semantic proof.

Optional audio cues have `frame`, `duration` in seconds, `frequency`, `gain` and `kind` (`bell`, `pop`, `purr`). These are conventional synthesized accents, not narration, music generation or a video model.

See `get_schema` for exact limits. `scripts/create_cat_president.py` and `scripts/create_space_toaster.py` demonstrate different art and actions. Read them for construction techniques, then invent the content your brief needs.

## Trajectories and contact

`animation_kit.motion.arc(start, end, origin, destination, lift=60)` returns `x`/`y` tracks sampled at integer frames. Unpack them into a node with `**arc(...)`. Positive lift arches upward; endpoints match exactly. Author anticipation, landing poses and follow-through separately; an arc is not a walk cycle.

`follow_anchor(frames, transforms, anchor=(0,0))` bakes a point through an outer-to-inner transform chain to world `x`/`y` tracks. Include every parent and use every rendered frame during rotating contact. Place the prop at the shot root; exclude camera transforms. A shared parent group is often simpler for a permanently attached object. This follows one point, not the object's full orientation or a collision surface.

At a handoff, match the free object's position and rotation to the attached version at an exact frame, then use `hold` opacity keys to exchange them. Inspect neighboring frames and keep only one visible version. Both helpers compile declarative tracks, accept at most 500 samples and provide no physical simulation.
