# Hellfeather

![Hellfeather game icon](Assets/Hellfeather.png)

Hellfeather is a dark fantasy action RPG inspired by Diablo II, built with Quaxel Engine using the Duck programming language. Battle demonic creatures, explore cursed dungeons, collect legendary loot, and fight your way through a world consumed by darkness and feathers.

[Play Hellfeather on itch.io](https://pepeduke.itch.io/hellfeather)

## Development

Game code lives in `Source/`. `Hellfeather.dkp` references the separate
`../Quaxel-Engine/Quaxel.Headless.dkp` library project. The Windows configuration
references `Quaxel.Windows.dkp`. Only this game defines `Main`.
Keep Duck, Quaxel-Engine and Hellfeather as sibling directories by default.

```powershell
# From this repository (builds the engine and game together):
./build.ps1
./.duck/build/debug/Hellfeather.exe

# Optimized build:
./build.ps1 -Profile release
./.duck/build/release/Hellfeather.exe
```

`Hellfeather.flags.toml` holds the build flags, such as `CHEATS`, and what each
profile sets them to. Debug builds have the console's cheat commands and release
builds do not; `./build.ps1 -Profile playtest` is optimized like release but
keeps them. `--define CHEATS=true` after a `duck build` sets one for that build.

Use `-DuckRoot <path>` to locate another Duck toolchain. Build that toolchain
first with CMake as described in the Quaxel Engine README. Changing the engine
location requires updating `references` in the game manifests.

The default headless executable runs three simulation steps totaling 0.05 seconds.
Build outputs are ignored under `.duck/`.

Gameplay tests run without a GPU:

```powershell
../Duck/duck.cmd test Hellfeather.dkp
```

## Selecting a backend

```powershell
./build.ps1 -Platform headless
./.duck/build/debug/Hellfeather.exe

./build.ps1 -Platform windows
./.duck/build/windows/debug/Hellfeather.exe
```

With an activated Emscripten SDK, build and serve the browser version:

```powershell
./build.ps1 -Platform web -Profile release
python ../Quaxel-Engine/Tools/Web/serve.py .duck/build/web/wasm64/release/site
```

Open `http://127.0.0.1:8000/` in a browser supporting WebGPU,
WebAssembly Memory64 and JSPI. Click New Character or Continue to play.
Saves stay in this browser at the same origin. For command-line starts, pass
one URL parameter per argument, for example `?arg=--start&arg=mill`. That works only on this computer.

The same build makes `Hellfeather-itch.zip` beside `site/`, the upload for
itch.io. Every game there shares one address, so that version has no
"Stay logged in", keeps a second copy of saves, and logs in through a window
on hellfeather.net (`Web/login`), where other games can't read the password.

`Web/` holds the pages of hellfeather.net; each deploy puts them on the server
with the browser game. `python Tests/web_udp.py` plays the browser version
online against a local server in a hidden Chrome, and
`python Tests/web_compare.py FOLDER` takes the same pictures on Windows and in
the browser, side by side.

All configurations compile the same game source. The x64 Windows build
requires the Vulkan SDK and opens a resizable window. Use `--no-menu` to start playing immediately, and `--res 1920x1080` to open the window at another size in pixels.

## Gameplay and controls

An isometric camera follows the warrior through a generated world of valleys, rivers and mountains. Clearing types live in `Source/World/Terrain.dk`. She starts inside the walls of Ravenford, laid out in `Source/World/Ravenford.dk` and drawn in `Source/Acts/ActOne/RavenfordArt.dk`. Its gate opens onto the single road that joins the town to the rest of the level. WASD moves Wren. Aim with the mouse to keep facing a target while strafing or backing away. Evil ducks wait in the clearings in groups, chase her once she comes near and peck when in reach. Enemy types and groups are data in `Source/Enemies/EnemyData.dk`, and `Source/Enemies/EnemySpawner.dk` rolls them into the level and wakes them as she approaches. I opens the inventory on the right, where clicking picks up, places and equips items. Clicking elsewhere uses the action assigned to that mouse button. Damage depends on the weapon and the target. Enemies in the regular level stay defeated. Custom placements can enable respawning with `Respawns=true`. Enemies have a chance to drop items and gold, set by the loot tables in `Source/Enemies/EnemyData.dk`. Each zone has an area level (`HellfeatherZoneNames.Level` in `Source/World/Zones.dk`) that rises from Ravenford out to the Undercroft, and each loot entry's `MinLevel` and `MaxLevel` gate the item bases it drops, so later zones roll better bases such as ring mail, great helms and flanged maces.

Each item is drawn once, which gives it both its inventory icon and its voxel model. The pictures in `Source/Items/ItemPictures.dk` are generated: `Tools/ItemArt/generate.ps1` makes a pixel-art image per item with the local ComfyUI workflow into `Assets/ItemArt`, and `python Tools/ItemArt/convert.py` scales each one to its inventory size and the palette in `Source/Items/ItemArt.dk` (needs Pillow). Prompts and per-item options live in `Tools/ItemArt/items.json`. Icons carry only colors; the UI shader draws their one-pixel outline. An item without an image of its own borrows the picture of the plain item it looks most like (`Likeness` in `Source/Items/ItemArt.dk`). Helmets lie on the ground as the model she wears on her head, and weapons, shields and helmets show on her through the models `Tools/Models/gear.py` writes to `Assets/`. Clicking the world while holding an item drops it beside her, and left-clicking a nearby item or its title picks it up. A right click, or a left click on an item out of her reach, still uses its action.

Pointing at an enemy names it on a plate at the top of the screen, whose border runs around the plate as its health bar; the name takes the enemy's rank color (normal, magic, rare or unique), set by `Rank` in `Source/Enemies/EnemyData.dk` and drawn by `Source/Enemies/EnemyPlate.dk`. Tab lays the automap over the middle of the view: the ground she has seen in each level, outlined against rock and buildings and turned like the camera's view, with her, the townsfolk, doors, stairs and open portals marked on it (`Source/UI/Panels/AutoMap.dk`).

Cutscenes (`Source/Story/Cutscenes.dk`) start from volumes on the ground: a ring or disc in one realm that fires once its scene's condition holds, then is removed. The save records each scene as seen (`cutscenesSeen`), so it never plays twice. While a scene plays the HUD is hidden behind letterbox bars, the camera is the scene's, and she takes no damage. Holding any key or mouse button for a second fills the skip bar in the bottom right corner and skips the scene. Skipping and finishing both end through `EndCutscene`, which gives back the camera, the HUD and her vulnerability. The first scene, the opening (`Source/Acts/ActOne/OpeningScene.dk`), waits on a ring around Ravenford that starts about twenty steps down the road past the bridge. Early in Act I, walking out shows ravens passing over, a feather fall settling on a flock of ducks, the flock turning on her, and one Cleave through it. Its sounds go in `Assets/Sounds/Cutscene`. `--cutscene opening` plays it as soon as the game starts, and `--cutscene-frames opening` opens it paused to look at frame by frame: Left and Right step a frame (held, they keep stepping), Up and Down a second, Space plays and pauses, Home goes back to the start and Escape ends it. Stepping back plays the scene again silently from its start, which lands where it was because its randomness is seeded.

Health and mana show as voxel globes in the bottom corners, built in `Source/UI/Hud/Globes.dk`. Between them sits a raven-framed action bar. Its two largest wells are left and right click. Q, E, F and the number keys 1–4 trigger seven additional action slots. H opens a raven portal. The five icons stacked at the left end of the action bar open Runes (R), Inventory (I), Quests (L), Stats (C) and Passives (P). Clicking a slot opens a picker above the bar, and clicking an action there puts it in the slot. The equipped weapon determines the basic attack, which costs no mana. A bow uses arrows from the equipped quiver. The right mouse button starts with the active rune for the chosen origin.

| Origin | Starting weapon | First skill |
| --- | --- | --- |
| Miner | Hand axe | Cleave |
| Scholar | Ember wand | Fireball |
| Raven Keeper | Bone wand | Crow Strike |
| Poacher | Hunting bow and loaded quiver | Piercing Shot |

Matthew offers a choice of runes from that origin. Once Wren has the Tithe-mark, Moth sells the same family alongside other runes. Any origin can learn other skills by changing the board.

**Combos** build over three uses of a combo skill. Gold charges light up the available finishers. Spend the first on the same skill or another in its family. For the next two, switch skills within that family within 2.8 seconds each time. For example, use Cleave three times, finish with Cleave, then alternate Thrust and Cleave. Repeating the previous finisher starts a new sequence.

Once Jessa passes the Tithe-mark to Wren, press **Shift** to dash in the direction Wren is facing. Dash needs no rune or action slot. The arrow keycap beside the left raven tracks its three-second cooldown.

The number below each globe shows current health or mana. Side panels fit above the globes, leaving the action bar in place. Hover over gear to see the base stat, the implicit effect in teal, revealed modifiers in blue and any flavor text in gray.

**Returning to an area** preserves enemies, items and physical objects during that world. A new world resets them. Breakable supplies vary by area. The three grades have an 18%, 45% or 80% chance to yield loot on their first break.

Weapons deal a range of damage, rolled anew for every blow. Defense and enemy armor work as dodging: the lead of armor over the attacker's accuracy buys a chance to dodge that grows ever more slowly and never reaches 38%, so every blow can land. Later enemies add fire, cold or lightning to their physical damage, which her resistances lower. The rules live in `Source/Combat/Combat.dk`, and the stats panel (C) shows her damage range, accuracy and defense with its dodge chance. Rendering
pauses while the window is minimized. Models live in `Assets/`. The HUD in `Source/UI/Hud/Hud.dk` is written in
Duck markup. The game opens on a main menu drawn over a voxel scene of its own (the warrior by a campfire on a floating crag, the title in voxel letters behind her), built in `Source/UI/Menus/Menus.dk`; `--no-menu`, `--start` and the other start options skip it. The main menu lists the saved characters (up to eight playthroughs, newest first); picking one dresses the warrior in the scene in what that character wears, Continue plays it, New Character starts another and Delete Character removes one after asking. In the game, Escape closes the open panels, or pauses with Resume, Save Game, Main Menu and Exit Game when none are open. Each character is a slot of two snapshots, `Saves/SlotN.a.sav` and `Saves/SlotN.b.sav` (`Source/Game/Saves.dk`): gzip-compressed JSON of what she carries and wears, level, passives, runes, the action bar, quest progress and lit waypoints, but not the world, so a loaded character wakes in Ravenford. Saving overwrites the older snapshot with the next `generation`, and loading takes the newest snapshot that reads, so a failed save never loses the one before it. Everything is saved by name, missing fields keep their defaults and unknown ones are ignored. `python Tools/Saves/savetool.py list`, `show 3`, `unpack 3 out.json` and `pack out.json 3` inspect and edit saves as plain JSON. It saves every two minutes of play, on Save Game, on going to the main menu and on quitting. Switching to another character rebuilds the game around her in the same window.

Act II, Rooms Remember, opens once Act I's last scene is over: the road past Saint Orra's Hospice on Orra's Hill leads to the Thornmere, a second overland level laid out like the Fenmarch (`Source/Acts/ActTwo/ActTwoTerrain.dk`) whose hub is the Pilgrims' Encampment. Her tent there becomes her residence, the Feather Fire before the shrine is its waypoint, raven portals open home to it, and Hesk, Tolly and later Corvin trade there; Edda's raven in its cage keeps the hoard. Around it lie the Hospice Road, the Thornmere Shallows, the heath and the weaving town of Thornwick with the Tithe-House, the Guildhall, the Inscription Loom and the Cloister of Looms. Below are the Cloister, Saint Orra's Records Cellar (by the hospice) and the three levels of its South Wing, ending in the Relay Chapel and Sister Carmine. Its six quests, people and dialogue are in `Source/Acts/ActTwo/ActTwo.dk`, its enemies' moves and the slows, roots, bleeding and marks they leave in `Source/Acts/ActTwo/ActTwoMoves.dk`, its items and merchants in `Source/Acts/ActTwo/ActTwoItems.dk`, and its tests in `Source/Acts/ActTwo/ActTwoTests.dk`. The quest log shows the act the story is in. `--start camp`, `thornwick`, `shallows`, `cloister`, `cellar`, `wing`, `chapel` and `in-tent` start there with the act open.

### Friends and groups

Press **G** while exploring online. Pick a player or enter a character
nickname to send a friend request. Open **Requests** to accept or reject.
Friendships and pending requests follow the character across logins.

Invite up to four online players to your group. Invitations expire after
one minute. Gather at Orra's Crossing, where only the leader needs to step
into the chalk. Choose a small circle and press **F6** for co-op, or use
the big circle for The Last Crown. The group stays together between runs.
Leaving a group keeps your friendships. If the leader leaves, the next
member takes over.

At Orra's Crossing and during co-op or The Last Crown, the left side of
the screen shows each teammate's health. Press **Tab** to find living
teammates on the map. Each diamond matches the color of a health bar.
Players outside your group or co-op run stay hidden on the map.

### The Last Crown

In online play, stand in the large chalk circle at Orra's Crossing. Step
off to cancel. Solos and groups share the same 50 seats. The match begins
after 12 seconds or when the queue fills. Bots fill vacant seats. Combat
and drops use only the equipment issued for this match.

* **Space** jumps from the raven. Steer with **WASD** and press **Space**
  again to brake with wings. The raven releases anyone still aboard at
  the end of the route. Wings open automatically close to the ground.
* **Tab** shows the five districts, your position, the raven route, the
  current ring and its next destination. The last small rings move.
* Start with an axe, **Q** for Cleave, **Shift** to dash, and **R** to
  rearrange your runes. Smash wooden chests or stand close and hold the
  left mouse button on a gilded chest. The first reward sockets Fireball
  on the right mouse button. Loot restores health and can add power or
  guard. Sever a pine or pillar at its base and dodge the falling trunk
  or stone. The impact can hit the person who cut it.
* Look for the occasional golden duck. Each hit pays out. Watch for
  raven deliveries and break a landed supply crate for two rare rolls.
* Colored arrows mark allies in the world. Allies share victory and
  cannot hurt each other. When you fall, watch a surviving teammate
  until the team wins or is eliminated.
  **F7** leaves early and forfeits the prize.
* The winners dance under floating crowns. Each winning player receives
  one **Roasted Duck** on their campaign character. Equip a stack of up
  to 100 in your head slot to wear the duck and display its count.
  Wins top up a worn stack first, then go to your bag, personal storage,
  or Bram at the Dry Feather if both are full. All match loot is discarded.

#### Reading the island at night

Follow brass lamps to doors and green lanterns to dry crossings. The roof
of a hall lifts when you approach. Each of the 20 halls holds a sealed
chest and a wooden box. The remaining 60 wooden boxes travel with the
caravans, fishing parties and work crews outside. A sealed chest goes
dark when somebody opens it.

* **Sun Court** has four terraced approaches. Read the brass hand in the
  mosaic to find the direction of the next announced circle. It points
  north while there is no bearing to show.
* **Cinder Barrows** has three active craters. Keep moving across lava.
  When a falling stone marks the ground, leave the blast radius or get
  behind cover before it lands. The stone cannot follow you.
* **Rosemarsh** lets you cut through the shallows at 66% speed. The
  boardwalks and stepping stones keep your normal pace.
* **Gilt Quay** has narrow crossings between the locks and cargo yards.
  The lighthouse sweeps the long pier on the south shore.
* **Blackpines** has a mill, a ravine and log bridges. Watch the
  gold-banded trunks along the trails. They can fall across the road.

Marsh and Lava appear beside your other debuffs while you are on that
ground. Hover the icon for the effect. Each district has two patrols and
a guardian at its center. Warnings lock onto a direction before impact.
Below half health, guardians recover faster and can repeat their second
attack. The following openings are worth watching for.

| District | Local creature | Guardian | How to dodge |
| --- | --- | --- | --- |
| Sun Court | Sun Scarab | Solwarden | Move past the sweep or step inside the eclipse ring. |
| Cinder Barrows | Slag Tick | Kilnmaw | Cross the line of blasts sideways and look for gaps between vents. |
| Rosemarsh | Reed Skipper | Mirebloom | Leave the lash lanes before the roots close in. Stay on dry ground for speed. |
| Gilt Quay | Pot Hermit | Brassclaw | Slip between the pincers or move clear of the anchor line. |
| Blackpines | Pine Moth | Thornhart | Sidestep the charge. Put a standing trunk in its path. |

#### Testing The Last Crown

For an offline art check, the debug client accepts `--start island X Z`
in local metres from Sun Court. Try `0 6`, `3 -66`, `74 -37`, `4 99`
or `-63 10`. Use a real match for damage, loot and the changing ring.
Rebuild client and server together after changing the island or its
networked hazards.

For staging, build the debug Windows client and use
`python Tests/royale_udp.py` with the staging test account in
`testuser.env`. This runs a hidden client on port 7778 and saves a film in
`.duck/agent`. For two hidden clients on local UDP, build the Windows
server and run `python Tests/royale_pair_udp.py`. Use
`python Tests/group_udp.py` to test friend requests, invites, co-op
and a shared drop with only the leader in the circle. The optional server
soak test runs a full match with `--define ROYALE_SOAK=true`.

### Rune board and weaving

Press **R** after receiving the Tithe-mark. The board has 10 columns and 13 rows. Four slots start open. Spend a point on a plus sign to open a neighboring slot. Runes sharing an edge can empower one another. A support affects each connected group of matching skills it touches once. Try **Added Cold** beside Fireball to give it the Cold tag, then put **Cold Snap** beside the same group. Removing Added Cold turns the snow effect off.

Right-click a socketed **Skill Rune** for its 4x4 board. It can hold copies of one active skill plus supports. The outer board treats the whole stone as that skill, with its inner bonuses intact.

Both workshop tabs are exclusive to the **Inscription Loom** in Thornwick. After Agnet's Act II lesson, take the thread and collect the blanks. Use the Loom again and choose **Craft or combine runes**. Stepping out of reach closes the workshop. Pressing **R** returns to the regular board.

* **Craft** requires a blank and thread. On the 9x9 grid, click a known symbol for a guide or draw freehand, then press **Weave**. Click a square as the shuttle crosses the green band. Click a filled square again to erase it. **Finish** spends both materials at 80% accuracy or better. A perfect inscription gains **Well made** and 5% power. Hesk and Corvin sell supplies.
* **Combine** takes three bag copies of the same active rune and tier. Each upgrade adds 10% power, up to T6. The workshop uses ordinary copies first. Three perfect copies make a perfect upgrade. Keep the cursor empty for the result.

## DDGI and probe debugging

Dynamic diffuse global illumination (DDGI) is off by default in both play and benchmarks. From the Hellfeather repository root, build the Windows release and launch directly into Ravenford to inspect the probes.

```powershell
./build.ps1 -Platform windows -Profile release
./.duck/build/windows/release/Hellfeather.exe --probe-debug
```

Cyan spheres mark fine probe centers and orange spheres mark coarse probe centers. Buildings and terrain hide probes behind them. Press **F8** while DDGI is enabled to show or hide the spheres. Press **F9** to color the surfaces by their actual indirect-light blend. Cyan shows fine probes, orange shows coarse probes, and magenta shows ambient fallback. Press F9 again to return to the previous view.

| Launch option | Behavior |
| --- | --- |
| `--ddgi` | Enables DDGI with markers hidden and prioritizes visible surfaces and nearby motion for updates. |
| `--probe-debug` | Enables DDGI, shows the markers and skips the main menu. |
| `--ddgi-uniform` | Enables DDGI and selects update candidates uniformly across resident probes. Both schedulers trace up to 4,096 rays per frame and skip duplicate probe selections. |
| `--no-ddgi` | Explicitly selects the default ambient lighting. |

## Rendering and two-player benchmarks

Build the release targets from the Hellfeather root. The web build needs the Emscripten environment.
Run one workload at a time on an otherwise idle machine.

```powershell
./build.ps1 -Platform windows -Profile release
./build.ps1 -Platform web -Profile release
../Duck/duck.cmd build Hellfeather.Server.dkp --profile release
python Tests/render_benchmark.py --repeat 3 --logs .duck/baseline
python Tests/coop_udp.py --benchmark
python Tests/pair_latency.py
```

The rendering runner uses a hidden Windows window and a fresh local Chrome profile in turn.
Use `--platform windows` or `--platform web` and `--scenes dense combat` to narrow a run.
Each JSON line gives frame count, FPS, displacement, mean and P95 wall and GPU milliseconds,
and mean GPU time per pass. Compare repeated runs of the same backend and scene at 1920x1080.
Vulkan measures the command buffer. WebGPU sums timestamped passes, excluding gaps and copies.
Without timestamp queries the browser still reports wall times and returns null for GPU time.
The browser has no Windows thread-time counter. The runner requests uncapped presentation.
On localhost a single scene also works with `?uncapped&arg=--benchmark-scene&arg=dense`.

| --benchmark-scene | Workload after warmup |
| --- | --- |
| walk | Original Ravenford walk |
| dense | Same walk through 80 additional render-only trees |
| heavy | Stationary camera with 80 trees stacked behind a solid foreground cube |
| low | Same tree assets spread across the view with the cube behind them |
| lights | Same walk with the existing 12 shadow-casting test lights |
| combat | Four RoadDrakes and stationary fireball casts requested at steps 1, 41 and 81. The runner passes `--seed 7` to repeat combat rolls. Use the same flag for manual captures. |
| landscape | Walk with 2.5 times the camera extent, keeping normal terrain streaming |
| physics (runner only) | Existing debris rain and settling test using `--benchmark-physics` |

The runner includes all six workloads by default. Physics reports mean simulation step
time in `physics_ms` and leaves walking displacement null.

The co-op benchmark reuses the 300-step encrypted UDP test with two real clients, enemies,
hits and shared loot. The isolated server uses temporary accounts and a fresh ledger.
`--benchmark-pair` on the server buffers up to 36,000 tick durations in microseconds
and prints them at shutdown. Only ticks ending with two connected peers count. This includes
login and world entry, and excludes time sleeping between ticks. The JSON reports mean, P95,
maximum, number over the 60 Hz budget, actor frames and client counters. A failing smoke
check still exits nonzero. Use `--profile debug` to diagnose a debug build.

The local latency test also reports server tick times for the waypoint round trip.
The latency test sends two clients to Orra's Crossing, moves them apart, then checks ten
one-second samples against each other's positions. It reports client-observed RTT and loss
(rounded to whole milliseconds and percent), plus correction deltas. For staging use
`python Tests/pair_latency.py --staging testuser.env second-test-user.env` with two different
existing staging accounts whose first characters are in Ravenford. This uses the configured
online host on UDP 7778 and returns both characters to Ravenford. It neither restarts the
service nor measures its internal tick time. Use the isolated co-op run for server timing.

## Ravenford walking benchmark

From the repository root, build and run the Windows release executable.

```powershell
./build.ps1 -Platform windows -Profile release
./.duck/build/windows/release/Hellfeather.exe --benchmark --no-ddgi
./.duck/build/windows/release/Hellfeather.exe --benchmark --ddgi
```

The benchmark opens a 1920x1080 window and warms up at the normal Ravenford spawn for 30 simulation ticks, holds A
for 120 ticks (two simulated seconds), then closes the window. The console reports
window resolution, frame count, mean frame time, average FPS, and horizontal distance from spawn.
The benchmark requests immediate presentation, falling back to mailbox and then FIFO, and prints the selected mode.
Wall time includes presentation pacing. The summary also reports main-thread CPU
execution (Windows user + kernel thread time) and GPU elapsed time between Vulkan
timestamps bracketing the frame command buffer, including the final image copy.
CPU and GPU can overlap. Windows thread accounting can give coarse individual
samples, so use the CPU average over the walk for comparisons. Leave the window
at its initial size and keep it active when comparing builds.

Use `--cpu-profile` to run the walk with exclusive main-thread section timings. Each section reports mean milliseconds per rendered frame. Elapsed time includes waits. The CPU estimate allocates the measured Windows thread time in proportion to the thread cycles spent in each section. Audio mixed on the worker thread is outside these measurements.

Use `--perf-trace FILE.json` to record the walk's measured frames as a performance trace: every engine and Hellfeather section, frame by frame, plus the audio thread's blocks. Open it in Quaxel-Engine's PerfInspector (or Perfetto):

```powershell
./.duck/build/windows/release/Hellfeather.exe --benchmark --perf-trace ravenford-trace.json
../Quaxel-Engine/.duck/perfinspector/debug/PerfInspector.exe ravenford-trace.json
```

Use `--benchmark-physics` (optionally with `--physics-chunks N`, default `128`) to rain broken voxel chunks onto Ravenford, let them collide, settle, and sleep, and record nested physics scopes (`broadphase buckets`, `terrain collision`, `placement collision`, `body-body collision`, `solver prepare`, `solver solve`, `integrate & sleep`) into PerfInspector:

```powershell
./.duck/build/windows/release/Hellfeather.exe --benchmark-physics --cpu-profile
./.duck/build/windows/release/Hellfeather.exe --benchmark-physics --perf-trace physics-trace.json
../Quaxel-Engine/.duck/perfinspector/debug/PerfInspector.exe physics-trace.json
```

Add `--frame-times` to record each measured frame. After the walk, the game prints
the total elapsed milliseconds and three series in matching frame order: wall,
main-thread CPU, and GPU milliseconds.
To save the summary and samples together, run:

```powershell
./.duck/build/windows/release/Hellfeather.exe --benchmark --frame-times > ravenford-frame-times.txt
```

The benchmark reports mean GPU lighting-pass time. Use `--benchmark-lights 0`,
`--benchmark-lights 1`, or `--benchmark-lights 12` for the same walk with a
fixed set of shadow-casting test lights around spawn. Add `--unshadowed-test-lights`
to compare the same test lights with their shadows disabled. Fire and smoke effects run in every
case. Plain `--benchmark` uses the regular brazier and campfire lights with DDGI off. The GPU lighting timer includes shadow updates and fullscreen lighting. With DDGI enabled it also includes probe selection, tracing and blending.
