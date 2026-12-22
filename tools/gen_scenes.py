#!/usr/bin/env python3
"""Generate the line-art scenes behind the event, depot, hospital and run-end screens
(dev tool, needs GEMINI_API_KEY and Pillow):

    python3 tools/gen_scenes.py [--only id,id] [--force]

Each scene is glowing line art on a dark ground, saved as a white mask in assets/scenes/<id>.png whose
alpha is the glow, so the screen tints it (ui/scene_art.gd). Skips files that exist. Every event in
nodes/event_data.gd needs one (tests/test_scene_art.gd).
"""
import base64, io, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/scenes")
MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
WIDTH = 1200
STYLE = (
    "Wide panoramic scene, 16:9, glowing line art: bright confident amber strokes of one even weight on a perfectly "
    "flat very dark navy background (#0a0e18), soft bloom glow on the lines, no fills, no shading, no gradients. The scene "
    "is large and fills most of the frame, seen from eye level with clear depth, and its outer edges thin out into empty "
    "darkness. No frame, no border, no text, no letters, no numbers, no logos, no watermark. Any people are faceless "
    "outlines. Dark industrial sci-fi colony under quarantine. Scene: ")

SCENES = {
    "depot": "a quartermaster's supply cage: chain link fence, tall shelves stacked with crates and cases, a counter with a hanging lamp over it",
    "hospital": "inside a field hospital tent: a row of cots with drip stands, a hanging lantern, a folding screen, tent poles and canvas folds",
    "quiet_streets": "an empty colony street with broken windows, leaning street lamps, drifting litter and a single supply case on the kerb",
    "run_lost": "seven soldier helmets resting on upright rifles stuck in the ground in a line, one lantern still burning among them, tendrils creeping toward them",
    "run_won": "a squad of four soldiers with a raised lantern walking out of a colossal broken gate toward the light, seen from behind",
    "survivors": "a sealed concrete stairwell with a handful of huddled colonists sitting on the steps around a small lamp and a medical case",
    "checkpoint": "a military gate with two floodlights, sandbag walls and two guards in gas masks holding rifles",
    "last_broadcast": "a tall relay mast on top of a grain silo at night with a horn loudspeaker, a crowd of still silhouettes standing below",
    "the_trial": "an abandoned field laboratory: one tall fridge standing open with racks of glowing vials, an overturned stool, benches with microscopes",
    "supply_cache": "a supply crate on a street with its parachute tangled on a leaning lamp post, cords hanging down",
    "bitten": "a lone colonist in a torn jacket standing in a stairwell doorway with both hands raised",
    "spore_bloom": "a road underpass choked wall to wall with huge fungal growths and hanging tendrils, spores in the air, crates visible at the far end",
    "whispers": "a single soldier standing stock still in the middle of a wide empty road, thin concentric waves rising out of a crack in the ground beneath",
    "arms_locker": "a wrecked bus shelter with a tall steel arms locker chained to its frame, pale ropey growths wrapped over the padlock",
    "sealed_armoury": "a heavy armoury blast door with a narrow slit window and a broken keypad with loose wires, rifle racks glimpsed inside",
    "back_alley_medic": "a laundromat turned into a clinic: a row of round-door dryers with cots and a drip stand between them",
    "air_support": "a military gunship aircraft banking low over colony rooftops with a searchlight beam sweeping down",
    "stragglers": "two exhausted soldiers sitting on rubble beside a burnt-out armoured truck, helmets off beside them",
    "the_bridge": "a long steel girder bridge over a canal with creeping tendrils climbing the girders and explosive charges strapped to the pylons",
    "field_chapel": "the inside of a small chapel with rows of pews, burnt-down candles and a barred double door, a round window above",
    "last_seat": "a massive checkpoint gate cranked open a narrow gap, light spilling through, a winch with a taut cable, one figure being helped toward it",
    "source_signal": "a circle of field radios and headsets on the ground at the edge of an enormous round drill shaft, waves rising from the depths",
    "recovery_team": "four figures in full hazard suits with visors standing in a line, the one in front setting down an open cold box",
    "choir_stall": "a market stall under a tram bridge hung with organic glowing pods like lanterns, shelves of jars with small creatures inside, a hooded woman behind it",
    "flooded_metro": "a flooded underground metro platform, the roof of a sunken tram breaking the surface, a large ripple in the dark tunnel",
    "lab_terminal": "a dark research office with rows of dead computer monitors and a single lit screen on a desk with an empty chair",
    "okafor_orders": "a long column of civilians with bags walking along a harbour road toward waiting ferries, seen from behind a barricade",
    "harbour_ferry": "an old passenger ferry moored at a harbour wall, crowded deck, gangway down, smoke from its funnel",
    "black_market": "an underground parking garage turned into a market: work lamps on stands, tables of gear, a generator, a few traders",
    "quarantine_ward": "a long hospital corridor ward with rows of beds and sleeping strapped-in patients, plastic sheeting taped over the doorway, one nurse",
    "cage_lift": "a mine shaft personnel cage lift hanging by a cable over a bottomless round shaft, with a large hand crank on the platform",
    "miners_refuge": "a round steel refuge chamber bolted into a rock tunnel, its hatch open, miners with headlamp helmets sitting inside",
    "root_vein": "a colossal pulsing root as thick as a train running along the wall of a mine gallery, smaller roots branching from it",
    "drill_crew": "a huge tunnel drilling machine with its cutting head, crew figures overgrown into the machinery by vines at their stations",
    "seismic_charges": "a mine gallery with rock pillars wired with explosive charges, cables running to a plunger detonator, two soldiers kneeling",
}


def generate(prompt: str) -> bytes:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {"contents": [{"parts": [{"text": STYLE + prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}}
    req = urllib.request.Request(url, json.dumps(body).encode(), {
        "Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.load(r)
    for part in data["candidates"][0]["content"]["parts"]:
        if "inlineData" in part:
            return base64.b64decode(part["inlineData"]["data"])
    raise RuntimeError("no image in response")


def to_mask(png: bytes) -> Image.Image:
    """Dark-ground line art to a mask: the ground (a wide blur's darkest level) goes, lines come up to full."""
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
    r, g, b = im.split()
    lum = ImageChops.lighter(r, g)
    small = lum.resize((lum.width // 8, lum.height // 8), Image.BOX).filter(ImageFilter.MinFilter(9))
    ground = small.filter(ImageFilter.GaussianBlur(8)).resize(lum.size, Image.BICUBIC)
    a = ImageChops.subtract(lum, ground)
    top = sorted(a.resize((300, a.height * 300 // WIDTH), Image.BOX).getdata())[-450]   # a bright line, once averaged
    k = 255.0 / max(60, min(200, top * 1.5))
    a = a.point([max(0, min(255, int((v - 9) * k))) for v in range(256)])
    # Feather the outer edge so no scene ends in a hard line (and corner smudges go).
    m = Image.new("L", (60, 34), 0)
    m.paste(255, (4, 3, 56, 31))
    a = ImageChops.multiply(a, m.filter(ImageFilter.GaussianBlur(1.6)).resize(a.size, Image.BICUBIC))
    return Image.merge("LA", (Image.new("L", a.size, 255), a))


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].split(",")
    todo = [k for k in SCENES if (only is None or k in only)
            and ("--force" in sys.argv or not os.path.exists(os.path.join(OUT, k + ".png")))]

    def one(k: str) -> str:
        for _ in range(3):
            try:
                to_mask(generate(SCENES[k])).save(os.path.join(OUT, k + ".png"))
                return "wrote " + k
            except Exception as e:   # the API drops the odd request; try again
                err = e
        return f"FAILED {k}: {err}"

    with ThreadPoolExecutor(6) as ex:
        for line in ex.map(one, todo):
            print(line)


if __name__ == "__main__":
    main()
