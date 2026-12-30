# Canvas shelter: notes for AI agents

A sheet over a rope, pegged down, in 22 separate pieces. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. If `asset-format` is beside this folder, it's `../asset-format/AGENT_GUIDE.md`. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Canvas shelter.json` | The recipe: every setting, part and position. **This is the master** |
| `Canvas shelter.blend` | The adjustable assembly, built from the recipe. Don't edit it by hand |
| `asset.json` | The version, and which other repositories it needs |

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
- **Changing the sheet's size** leaves the extra cloth sticking out flat, unless you give [Cloth drape](https://github.com/StoryUniverseStudio/cloth-drape) a new shape.
- **Ready-made versions aren't stored here.** Build them with `--make`, and don't commit them.

## Change it

Edit the recipe, then follow the shared guide. Check a knot and a peg close up.
