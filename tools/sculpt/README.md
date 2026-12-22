# Sculpted characters

The squad, civilians, the infected, the looters, the Breaker, every gun and the soldiers' clips are modelled here in plain
Python: no Blender, no bought or downloaded art.

    pip install numpy scipy scikit-image numba xatlas fast-simplification pillow
    python3 tools/sculpt/make.py                 # everything, into assets/characters/sculpt
    python3 tools/sculpt/make.py runner          # or by name: runner breaker trooper guns soldier_anims
    python3 tools/sculpt/make.py --preview 3 --out /tmp/look runner     # coarse and fast, elsewhere

Then let Godot reimport (`godot --headless --import`) and look at the result in the game:

    xvfb-run godot --rendering-driver opengl3 -s tools/shot_models.gd -- out=/tmp shots=close,tactical
    xvfb-run godot --fixed-fps 24 --rendering-driver opengl3 -s tools/shot_models.gd -- out=/tmp/f film=runner

Soldiers start from `trooper.kit()` (parts by name, shapes in `soldier.py`) and swap in their own.
People on the other side start from `people.py`: clothes to share, and the walks, flinches and falls of those
who carry no gun. Colony Security's uniform is `security.py`; infected bodies share `infected.py`.

## How a model is made

1. A model file (`runner.py`, `breaker.py`, `guns.py`, ...) describes parts as signed
   distance shapes from `sdf.py`, each with a paint function from `paint.py` and the bones it follows.
2. `build.py` turns each part into a mesh (marching cubes, then simplified), unwraps it, and bakes
   every texel straight from the shape, so rivets, seams and wrinkles too small for the mesh still
   land in the normal, occlusion and colour maps.
3. Clips are written as poses over time with `anim.py` (forward kinematics plus two-bone IK, so feet
   stay planted) and saved in the same `.glb`.

Axes: metres, Y up, facing +Z, the character's left is +X.

## What the game expects

- Textures per model: `_albedo` (alpha is the team colour mask), `_normal`, `_orm`, and `_glow`
  (red: team light, green: Bloom teal, blue: lamp amber). `view/sculpt.gdshader` reads them. The
  `.webp.import` files are committed because Godot's defaults leave out mipmaps.
- Soldiers use the shared humanoid skeleton (`soldier_skeleton.json`) plus a `gun` bone, so the
  clips in `soldier_anims.py` also drive the older bodies. Creatures have their own skeletons, and
  `SkinnedBody` finds their clips by the end of the name (`_Idle`, `_Run`, `_Attack`, ...).
- Numbers that must agree with the game: hit and release times (`STRIKE_AT`, `RELEASE_AT`,
  `LAND_AT` in `view/skinned_body.gd`), the length of each `_Run` clip (one stride at the speed units move), and gun
  sockets (`python3 tools/sculpt/guns.py` prints the table in `view/gun_models.gd`).
- What soldiers wear is in `worn_armour.py`, `worn_kit.py` and `worn_growths.py`, one function per look, named after
  the item, mutation or body part. Each is modelled in place on the Trooper and cut into one mesh per bone
  (`<look>__<bone>`), which `view/worn_parts.gd` hangs on any soldier. Pocket items are modelled round the origin
  instead and placed by `view/gear_kit.gd`. A new item needs a look here; `tests/test_view.gd` says which are missing.
