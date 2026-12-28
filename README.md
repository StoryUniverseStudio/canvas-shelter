# Canvas shelter

A canvas shelter for Blender: a sewn sheet hung over a rope between two trees and pegged down.

![A canvas shelter between two trees](images/preview.jpg)

- **Every piece is separate:** the sheet, the ridge rope, ten cords and ten pegs
- **Real sewing and real rope:** seams, stitches, bound holes and twisted strands are all modelled
- **Sun shines through** the canvas
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

**The trees aren't included.** The bark in the pictures is [Oak bark](https://github.com/StoryUniverseStudio/bark-oak) on a [Log](https://github.com/StoryUniverseStudio/log).

## Quick start

The pegs and materials come from other repositories, so those folders have to sit beside this one. This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/canvas-shelter
python3 asset-format/asset_tool.py fetch canvas-shelter
```

Then open one of these, or append the **Canvas shelter** collection:

| File | For | Faces |
|---|---|---|
| `Canvas shelter.blend` | Changing the pieces | Depends on Detail |
| `Canvas shelter - Hero.blend` | Close-ups | 3,378,933 |
| `Canvas shelter - Standard.blend` | Normal shots | 153,380 |
| `Canvas shelter - Background.blend` | Filling a scene | 7,621 |

Move or turn it with the empty in the middle, which is at ground level. Made and tested in Blender 5.3. Older versions haven't been tested.

## Placing it between trees

- **The trunks** should be 2.35 metres either side of the middle, along X, and about 28 cm thick at the rope.
- **The rope** is 1.2 metres up.
- **For other trees,** open `Canvas shelter.blend` and edit the ends of the ridge rope, which is a curve.

![Looking in from one end](images/inside.jpg)

## Changing it

- **Move, delete or swap** any piece. Nothing else depends on it.
- **Oiled canvas:** swap the sheet's material for **Oiled canvas** from [Canvas](https://github.com/StoryUniverseStudio/canvas).
- **Sewing, patches and dirt:** open `Canvas shelter.blend`, select the sheet, and change its **Cloth sheet** modifier. [Cloth sheet](https://github.com/StoryUniverseStudio/cloth-sheet) explains the settings.
- **Size:** the resting shape was simulated for a sheet 3.1 × 3.05 metres. For another size, run `source/drape.py` again, as below.

![The knot at one end of the ridge rope](images/knot.jpg)

![A cord from a bound hole to its peg](images/peg.jpg)

## What it's made from

| Piece | Repository |
|---|---|
| The sheet | [Cloth sheet](https://github.com/StoryUniverseStudio/cloth-sheet) |
| Ridge rope and cords | [Rope](https://github.com/StoryUniverseStudio/rope) |
| Pegs | [Wooden peg](https://github.com/StoryUniverseStudio/wooden-peg) |
| Materials | [Canvas](https://github.com/StoryUniverseStudio/canvas), [Hemp](https://github.com/StoryUniverseStudio/hemp) and [Oak wood](https://github.com/StoryUniverseStudio/wood-oak) |

## Getting the Hero file

`Canvas shelter - Hero.blend` is 126 MB, so it's attached to the [release](https://github.com/StoryUniverseStudio/canvas-shelter/releases) and doesn't come with a clone. Either:

- **Use the tool:** put [Asset format](https://github.com/StoryUniverseStudio/asset-format) beside this folder and run `python3 asset-format/asset_tool.py fetch canvas-shelter`. It downloads the file and checks it.
- **Or by hand:** download `Canvas.shelter.-.Hero.blend` from the release, rename it to `Canvas shelter - Hero.blend`, and put it in this folder.

## Rebuilding it

`python3 asset-format/asset_tool.py fetch canvas-shelter --build` gets everything needed. Then, from this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

To change how the sheet hangs, edit `source/drape.py` and run it the same way first.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and exact versions of what this needs are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The linked materials are made from these, with their colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Canvas | Fabric 066 | [ambientCG](https://ambientcg.com/a/Fabric066) | [CC0 Textures](https://cc0-textures.com/t/cc0t-fabric-066) | [8K JPG](https://ambientcg.com/get?file=Fabric066_8K-JPG.zip) |
| Pegs | Wood 049 | [ambientCG](https://ambientcg.com/a/Wood049) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-049) | [8K JPG](https://ambientcg.com/get?file=Wood049_8K-JPG.zip) |
| Ends of the pegs | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.0.1:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.0.0:** first version
