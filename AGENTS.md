# Canvas shelter: notes for AI agents

A sheet over a rope, pegged down, in 22 separate pieces. `README.md` explains it to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `Canvas shelter - *.blend` | The shelter at each detail level. The sheet and ropes are fixed shapes stored here. Pegs and materials are linked |
| `Canvas shelter.blend` | The same, with modifiers and curves, for changing it |
| `source/canvas_shelter.py` | Where every rope and peg goes. **This is the master** |
| `source/drape.py` | Simulates the hanging cloth and writes `drape.json` |
| `source/drape.json` | The resting shape, as a grid of points |
| `source/build.py` | Rebuilds every `.blend` here |
| `asset.json` | The version, and which other repositories this needs, at the exact versions used. [Format](https://github.com/StoryUniverseStudio/asset-format) |

**`Canvas shelter - Hero.blend` isn't in git.** It's attached to the GitHub release, and `release_files` in `asset.json` has its size and checksum. Run `asset_tool.py fetch` from [Asset format](https://github.com/StoryUniverseStudio/asset-format) to get it. If you rebuild it, update both and attach that exact file, because a rebuilt file never has the same checksum.

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Canvas shelter - Standard.blend", link=False) as (src, dst):
    dst.collections = ["Canvas shelter"]
bpy.context.scene.collection.children.link(dst.collections[0])
bpy.data.objects["Canvas shelter"].location = (0, 0, 0)
```

- **Keep the folders** listed under `open` in `asset.json` beside this one, or it has no pegs or materials.

## What to rely on

- **Origin:** an empty called `Canvas shelter`, in the middle at ground level. Every piece is its child.
- **Direction:** the ridge runs along X. The open ends face −X and +X.
- **Trees:** two trunks at X = ±2.35 m, Y = 0, with a radius of 0.14 m at the rope, which is about 1.2 m up.
- **Space:** about 2 m wide on the ground and 3 m long. The lower edges hang about 10 cm up, and the pegs stand about 15 cm further out.
- **Objects:** `Canvas shelter, sheet`, `ridge rope`, `cord 1` to `cord 10` and `peg 1` to `peg 10`. Cord 1 goes with peg 1.
- **Nothing is automatic between pieces.** There are no drivers, constraints or live physics.
- **Materials** are linked. The sheet has two slots, **Canvas** and **Linen thread**.

## Known traps

- **Uneven ground:** the pegs and cords were placed for flat ground.
- **`Resting shape`** in the adjustable file is the hidden grid that the sheet's **Drape** modifier follows. Don't delete it.
- **Pegs are found by name.** Renaming one in `wooden-peg` breaks these files.
- **Changing the sheet's size** without running `drape.py` again leaves the extra cloth sticking out flat.

## Change it

1. To move ropes or pegs, edit `source/canvas_shelter.py`. To hang the sheet differently, edit `source/drape.py` and run it first. The sizes, ridge height and sag have to match in both.
2. Get every repository it needs with `asset_tool.py fetch canvas-shelter --build`.
3. Run `blender -b --factory-startup --python-exit-code 1 -P source/build.py`. It stops if any surface has gaps or a piece has no material.
4. Look at renders of all three levels, including a knot and a peg close up.
5. Keep object names, the origin and the tree positions the same, because other scenes depend on them. If one has to change, make it a new major version.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
