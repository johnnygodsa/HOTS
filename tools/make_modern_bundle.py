import json
import shutil
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "HOTS-Modern"

PORTRAIT_ALT = {
    "Amazon": "amazon",
    "Greymane": "genngreymane",
    "NexusHunter": "nexushunter",
    "Tinker": "gazlowe",
    "Crusader": "johanna",
    "Dryad": "lunara",
}


def load_json(name):
    with (ROOT / name).open("r", encoding="utf-8") as f:
        return json.load(f)


def copy_file(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_optimized_png(src, dst, max_dim):
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        with Image.open(src) as image:
            image = image.convert("RGBA")
            image.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            image.save(dst, format="PNG", optimize=True, compress_level=9)
    except Exception:
        shutil.copy2(src, dst)


def portrait_candidates(key):
    stem = PORTRAIT_ALT.get(key, key.lower())
    return [
        f"ui_targetportrait_hero_{stem}.png",
        f"storm_ui_glues_draft_portrait_{stem}.png",
        f"storm_ui_ingame_heroselect_btn_{stem}.png",
    ]


def safe_reset_output():
    root = ROOT.resolve()
    out = OUT.resolve()
    if root not in out.parents:
        raise RuntimeError(f"Refusing to clear unexpected output path: {out}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)


def main():
    talents = load_json("hots_trilingual_talents.json")
    safe_reset_output()

    for name in [
        "hots_modern.py",
        "run_hots_modern.bat",
        "requirements.txt",
        "README_modern.md",
        "hots_trilingual_talents.json",
        "hots_heroes_data_zh-tw.json",
        "hots_heroes_data_zh-cn.json",
        "hots_heroes_data_en.json",
    ]:
        src = ROOT / name
        if src.exists():
            copy_file(src, OUT / name)

    portrait_src = ROOT / "heroes-images-master" / "heroportraits"
    portrait_dst = OUT / "heroes-images-master" / "heroportraits"
    copied_portraits = set()
    copied_icons = set()

    for key, hero in talents.items():
        if key.startswith("_"):
            continue
        for candidate in portrait_candidates(key):
            src = portrait_src / candidate
            if src.exists():
                copy_optimized_png(src, portrait_dst / candidate, 180)
                copied_portraits.add(candidate)
                break

        for talent_list in hero.get("talents", {}).values():
            for talent in talent_list:
                icon = talent.get("icon")
                if icon:
                    copied_icons.add(icon)

    ability_src = ROOT / "heroes-images-master" / "abilitytalents"
    ability_dst = OUT / "heroes-images-master" / "abilitytalents"
    existing_icons = 0
    for icon in sorted(copied_icons):
        src = ability_src / icon
        if src.exists():
            copy_optimized_png(src, ability_dst / icon, 48)
            existing_icons += 1

    print(f"Bundle: {OUT}")
    print(f"Heroes: {len([k for k in talents if not k.startswith('_')])}")
    print(f"Portraits: {len(copied_portraits)}")
    print(f"Talent icons: {existing_icons}")


if __name__ == "__main__":
    main()
