"""python3 tools/sculpt/make.py [--preview N] [--out DIR] names...   builds the sculpted characters."""
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
KINDS = ["trooper", "medic", "breacher", "hazmat", "vector", "reaper", "civilian", "runner", "spitter", "leaper", "shrieker", "brute", "bloater", "lurker", "burrower", "broodling", "brood_mother", "hooker", "stalker", "weaver", "sapper", "carapace", "hush", "drifter", "cutter", "torchman", "fence", "packrat", "broker", "colonel_hale", "choir_prophet", "lantern_echoes", "bore_engine", "the_source", "hive_node", "egg_sac", "spore_nest", "source_root", "coolant_valve", "rigger", "lookout", "fallen", "sharpshooter", "shieldman", "overwatcher", "emplacement", "sergeant", "grenadier", "field_medic", "netter", "handler", "sterilizer", "collector", "director", "acolyte", "cantor", "hound", "loader", "tender", "arc_welder", "relay", "carrier", "breaker", "guns", "worn_armour", "worn_kit", "worn_growths", "soldier_anims"]
OUT_NAME = {"soldier_anims": "anims_soldier"}


IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://assets/characters/sculpt/%s"

[params]

compress/mode=2
compress/high_quality=false
compress/lossy_quality=0.7
compress/hdr_compression=1
compress/normal_map=%d
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/fix_alpha_border=false
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=%d
detect_3d/compress_to=0
"""


# Import size per map, to keep the download small. Close-ups look the same as at full size; the
# full-size files stay in the repo, so raising a limit only takes a re-import.
SIZE_LIMIT = {"albedo": 1024, "normal": 1024, "orm": 512, "glow": 0}


def write_import(path, tex):
    """Godot's defaults have no mipmaps; these settings are committed next to the textures."""
    if not os.path.exists(path + ".import"):
        with open(path + ".import", "w") as f:
            f.write(IMPORT % (os.path.basename(path), 1 if tex == "normal" else 2, SIZE_LIMIT[tex]))


def main():
    a = sys.argv[1:]
    prev, out = 1, None
    if "--preview" in a:
        i = a.index("--preview")
        prev = int(a[i + 1])
        del a[i:i + 2]
    if "--out" in a:
        i = a.index("--out")
        out = a[i + 1]
        del a[i:i + 2]
    for kind in a or KINDS:
        t = time.time()
        m = importlib.import_module(kind)
        sk = m.skeleton()
        to = out or os.path.join(ROOT, "assets", "characters", "sculpt")
        os.makedirs(to, exist_ok=True)
        build.build(kind, m.parts(), sk, os.path.join(to, OUT_NAME.get(kind, kind) + ".glb"), to, getattr(m, "SIZE", 2048), m.clips(sk) if hasattr(m, "clips") else (), preview=prev)
        for tex in ("albedo", "normal", "orm", "glow"):
            f = os.path.join(to, "%s_%s.webp" % (kind, tex))
            if os.path.exists(f) and not out:
                write_import(f, tex)
        print("%s took %.0f s" % (kind, time.time() - t))


if __name__ == "__main__":
    main()
