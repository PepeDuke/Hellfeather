# Movie scripts (.qshot)

```
Hellfeather.exe --shot-file Shots/ducks.qshot          # render to the script's output
Hellfeather.exe --shot-file Shots/ducks.qshot --live   # watch it in a window instead
Hellfeather.exe --check Shots/ducks.qshot              # check it without running
Hellfeather.exe --shot-file Shots/ducks.qshot --verify # run it twice, confirm both runs match
```

## Batches

```
Hellfeather.exe --shot-dir Shots                       # render every .qshot in the folder, in name order
Hellfeather.exe --shot-dir Shots --out-dir Renders/ep1 # ...each to Renders/ep1/<script name>.mp4
Hellfeather.exe --shot-file a.qshot --shot-file b.qshot  # or a list of scripts
Hellfeather.exe --check --shot-dir Shots               # check them all, run nothing
Hellfeather.exe --verify --shot-dir Shots              # confirm each one repeats
```

Every script is checked before any of them runs; one bad script stops the batch
with exit code 2 and nothing rendered. The batch also stops if two scripts would
write the same video. Each script then runs in a fresh copy of the program, so
one failing or crashing does not stop the rest, and other flags (`--res`,
`--capture-fps`, `--live` ...) apply to every run. A script without an `output`
line renders to `Renders/<script name>.mp4` in a batch. A failed run keeps its
partial video for a look at what went wrong.

The batch ends with a table, and exits 0 when every run passed, 1 otherwise:

```
Batch results: 1 of 2 passed in 22s
  OK      Shots/a-quick.qshot      11s     Renders/a-quick.mp4
  FAILED  Shots/b-times-out.qshot  11s
```

Every run checks the whole script first and stops before starting the game if
anything is wrong, listing each problem as `file:line: message`.

Exit codes: `0` success, `1` the run failed (a step timed out, a target was
never found, rendering failed), `2` bad arguments or a script that fails its check.

A script can carry its own capture settings; command-line flags override them:

| Script line | Flag that overrides it |
| --- | --- |
| `output Renders/ducks.mp4` | `--capture FILE` (`--live` turns capture off) |
| `resolution 1080p` (or `1920x1080`, `720p`, `1440p`, `4k`) | `--res WxH` |
| `fps 60` (or `30`) | `--capture-fps N` |
| `audio on` (the output's name with `.wav`), `audio FILE.wav`, `audio off` | `--capture-audio FILE` |

## Repeatable runs

A shot always plays out the same: the world seed is pinned (`seed N`, default 7),
and every random stream the game rolls (combat, loot, merchants, falling
feathers) is seeded from it instead of the clock. Two renders of one script
give identical frames and audio.

### Scenes: `reseed`

The random streams are seeded once, at the start, so editing an early line (an
extra `wait`, one more enemy) changes every roll after it. `reseed <n>` starts
all of them afresh for scene `n` (combat, loot, enemy moves, feathers, sound
picks, particle patterns), so a scene rolls the same however the lines before it
changed:

```
reseed 1        # the intro
...
reseed 2        # the fight: same hits, misses and drops whatever the intro does
click on drake until dead drake
```

Reseeding fixes randomness only. What earlier scenes left behind still carries
over: where she stands, where the cursor is, corpses and items on the ground. A
scene that should play out identically also needs the same starting state.

`--verify` runs the script twice without encoding video and compares a per-step
fingerprint (player, enemies, ground items, inventory, random streams, the
virtual mouse and keys). It prints `Repeatable: ...` and exits 0, or names the
first step that differs and what changed, and exits 1. `--trace FILE` writes the
same fingerprint during any run, for comparing runs by hand.

Live (`--live`) runs follow the window's real frame rate, so they are not
step-for-step repeatable; renders and `--verify` are.

Missing output folders are created. Paths are relative to the working folder.

One command per line; `#` starts a comment, `"quoted text"` is one word.
Durations: `2s`, `1.5`, `500ms`, `30f` (fixed steps). The engine commands are listed
at the top of `Quaxel-Engine/Source/Engine/ShotDirector.dk`, and Hellfeather's own
(spawn, give, targets, conditions) at the top of `Source/ShotHooks.dk`.
