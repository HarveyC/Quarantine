# Characters: credits and how they're built

Except for `sculpt/`, the Bloom's props and the Drifter, every unit is a skinned character built by
`tools/build_characters.py` from public-domain (CC0 1.0) art by **Quaternius**
(https://quaternius.com), dressed with our own scripted gear, weapons and infection growths.

| Used for | Pack | Source | Licence |
|---|---|---|---|
| All humanoid bodies (squad, civilians, the infected, turned soldiers, Hale) | Universal Base Characters (Standard) | https://quaternius.itch.io/universal-base-characters | CC0 1.0 |
| Clips in `anims_ual1.glb` (idle, jog, crouch, hit, death, punch, jump, ...) | Universal Animation Library (Standard) | https://quaternius.itch.io/universal-animation-library | CC0 1.0 |
| Clips in `anims_ual2.glb` (zombie idle / walk / scratch, throw, radio call, ...) | Universal Animation Library 2 (Standard) | https://quaternius.itch.io/universal-animation-library-2 | CC0 1.0 |
| Lurker and Burrower body and clips | Spider, from Animated Enemies | https://poly.pizza/m/yRYJiAJyiM | CC0 1.0 |

CC0 needs no attribution; we credit Quaternius anyway. The untouched source zips and their
licence texts are kept on the repository's `cc0-assets-1` prerelease (see its LICENSES.md).
Only the free Standard tiers were used, and only files marked CC0 (no CC-BY models).

`textures/` holds the base characters' body textures, downscaled to 1024 px and shared by
every character (the glTF files carry no images).

## What is ours

Gear (helmets, plate carriers, pads, packs, the medic's kit, the breacher's shield), the
four rifles, the fatigues / rags / coats (copies of the body surface pushed out, so they
keep its skinning), infection growths and crystals, claws, sacs and egg clusters are all
built from code with the primitives in `tools/gen_models.py`.

Everything in `sculpt/` (the squad, civilians, Runner, Breaker, the guns, the soldiers' clips) is modelled,
painted and animated from scratch by `tools/sculpt`. It uses no third-party art; only the bone
layout of the soldiers follows the Universal Animation Library.

## Rebuild

    # once: download the cc0-assets-1 zips and unzip each into ~/cc0/x/<zip name>/
    pip install bpy                       # Blender as a Python module (or run inside Blender 4.2+)
    python3 tools/build_characters.py     # everything, or name some: anims trooper runner ...

Then reopen the project in Godot so it reimports. `view/skinned_body.gd` plays the clips;
`view/model_kit.gd` maps material names to the character shader's roles.

## Sketchfab models (CC BY 4.0, credit required)

Credited in game under Settings, Credits. Sources are fetched with `tools/fetch_sketchfab.py`
and retargeted by `tools/build_characters.py`.

| Used for | Model | Author | Link |
|---|---|---|---|
| Stalker | Alien Ninja Creature with 45 animations | Jungle Jim | https://sketchfab.com/3d-models/alien-ninja-creature-with-45-animations-d332cac883f54a2c98492e85f41455b2 |
| Brute | Chainsaw Brute (FPS Creator) | Yopp | https://sketchfab.com/3d-models/chainsaw-brute-fps-creator-95abe0a7474649ebaaaa3fcab0fdb9ab |
| Cutter | Axe Brute (FPS Creator) | Yopp | https://sketchfab.com/3d-models/axe-brute-fps-creator-c7d5a117ab0e4bb4a90542c0cc67347c |
| Hush | Numen Drone Rig | DM-913 | https://sketchfab.com/3d-models/numen-drone-rig-8add0f00f72a489f90ce36167942ae5d |
| Loader frame | Mech Drone | Willy Decarpentrie | https://sketchfab.com/3d-models/mech-drone-8d06874aac5246c59edb4adbe3606e0e |
| Sterilizer | Zombie Hazmat | LxNazarov | https://sketchfab.com/3d-models/zombie-hazmat-49b3b4307f6a4d2386fdb02354158d04 |
