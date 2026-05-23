import json
import re
import sys
import time
import unicodedata
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
SCRAPLING_ROOT = ROOT / "Scrapling-main"
if not SCRAPLING_ROOT.exists():
    SCRAPLING_ROOT = ROOT.parent / "Scrapling-main"
sys.path.insert(0, str(SCRAPLING_ROOT))

from scrapling.fetchers import Fetcher  # noqa: E402


INDEX_URL = "https://www.icy-veins.com/heroes/heroes-of-the-storm-quick-match-tier-list"
OUT_FILE = ROOT / "hots_heroes_data_en.json"
CACHE_DIR = ROOT / "tools" / ".icy_cache"


KEY_TO_GUIDE = {
    "KelThuzad": "Kel Thuzad",
    "LiLi": "Li Li",
    "LostVikings": "The Lost Vikings",
    "SgtHammer": "Sgt Hammer",
    "L90ETC": "E T C",
    "MalGanis": "Malganis",
    "DVa": "Dva",
    "Amazon": "Cassia",
    "Barbarian": "Sonya",
    "Butcher": "The Butcher",
    "Crusader": "Johanna",
    "DemonHunter": "Valla",
    "Dryad": "Lunara",
    "FaerieDragon": "Brightwing",
    "Firebat": "Blaze",
    "Medic": "Lt Morales",
    "Monk": "Kharazim",
    "Necromancer": "Xul",
    "NexusHunter": "Qhira",
    "Tinker": "Gazlowe",
    "WitchDoctor": "Nazeebo",
    "Wizard": "Li Ming",
    "MeiOW": "Mei",
}


def load_json(path):
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def write_json(path, data):
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def clean_text(value):
    text = re.sub(r"\s+", " ", value or "")
    text = text.replace(" ,", ",").replace(" .", ".").replace(" 's", "'s")
    return text.strip()


def normalize(value):
    text = unicodedata.normalize("NFKD", value or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def cache_name(url):
    return normalize(url)[:120] + ".html"


def fetch_html(url):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / cache_name(url)
    if path.exists():
        return path.read_text(encoding="utf-8")
    page = Fetcher.get(url, impersonate="chrome", timeout=45)
    body = page.body.decode("utf-8", "ignore") if isinstance(page.body, bytes) else str(page.body)
    path.write_text(body, encoding="utf-8")
    time.sleep(0.35)
    return body


def section_nodes(soup, marker):
    heading = soup.select_one(f"h2[id*='{marker}']")
    if not heading:
        return []
    container = heading.parent if heading.parent and "heading_container" in (heading.parent.get("class") or []) else heading
    nodes = []
    for node in container.find_next_siblings():
        if node.select_one("h2") or node.name == "h2":
            break
        nodes.append(node)
    return nodes


def section_paragraph_text(soup, marker, limit=2):
    texts = []
    for node in section_nodes(soup, marker):
        for paragraph in node.find_all("p", recursive=False):
            text = clean_text(paragraph.get_text(" "))
            if text:
                texts.append(text)
        if len(texts) >= limit:
            break
    return "\n\n".join(texts[:limit])


def parse_strengths(soup):
    return [clean_text(li.get_text(" ")) for li in soup.select(".strengths_weaknesses .strengths li") if clean_text(li.get_text(" "))]


def parse_weaknesses(soup):
    return [clean_text(li.get_text(" ")) for li in soup.select(".strengths_weaknesses .weaknesses li") if clean_text(li.get_text(" "))]


def parse_tips(soup):
    tips = []
    for node in section_nodes(soup, "tips-and-tricks"):
        for li in node.find_all("li"):
            text = clean_text(li.get_text(" "))
            if text and text not in tips:
                tips.append(text)
    return tips[:8]


def parse_builds(soup):
    builds = []
    for build in soup.select(".heroes_build"):
        title = clean_text(build.select_one("h3").get_text(" ")) if build.select_one("h3") else "Recommended Build"
        paragraphs = [clean_text(p.get_text(" ")) for p in build.find_all("p", recursive=False)]
        description = " ".join([p for p in paragraphs if p])
        talents = []
        for row in build.select(".heroes_build_talent_tier"):
            level = clean_text(row.select_one(".heroes_build_talent_tier_subtitle").get_text(" ")) if row.select_one(".heroes_build_talent_tier_subtitle") else ""
            rec = ""
            situational = []
            rec_link = row.select_one("a.heroes_build_talent_tier_recommended img")
            if rec_link and rec_link.get("alt"):
                rec = clean_text(re.sub(r"\s+Icon$", "", rec_link["alt"]))
            for maybe in row.select("a.heroes_build_talent_tier_situational img"):
                if maybe.get("alt"):
                    name = clean_text(re.sub(r"\s+Icon$", "", maybe["alt"]))
                    if name and name != rec:
                        situational.append(name)
            if level and rec:
                talents.append({"level": level, "recommended": rec, "situational": situational})
        if title and talents:
            builds.append({"name": title, "description": description, "talents": talents})
    return builds


def talent_lookup(hero_data):
    lookup = {}
    for talents in hero_data.get("talents", {}).values():
        for talent in talents:
            en = talent.get("name", {}).get("en")
            if not en:
                continue
            for value in [
                talent.get("nameId"),
                talent.get("buttonId"),
                talent.get("name", {}).get("zh-tw"),
                talent.get("name", {}).get("zh-cn"),
                en,
            ]:
                key = normalize(value)
                if key:
                    lookup[key] = en
    return lookup


def translate_talent_name(name, lookup):
    key = normalize(name)
    if key in lookup:
        return lookup[key]
    for lookup_key, en in lookup.items():
        if key and (key in lookup_key or lookup_key in key):
            return en
    return clean_text(name)


def fallback_builds(hero_key, zh_tw_data, talent_data):
    lookup = talent_lookup(talent_data.get(hero_key, {}))
    builds = []
    for build in zh_tw_data.get(hero_key, {}).get("builds", []):
        talents = []
        for tier in build.get("talents", []):
            match = re.search(r"\d+", tier.get("level", ""))
            talents.append(
                {
                    "level": f"Level {match.group(0)}" if match else tier.get("level", ""),
                    "recommended": translate_talent_name(tier.get("recommended", ""), lookup),
                    "situational": [translate_talent_name(item, lookup) for item in tier.get("situational", [])],
                }
            )
        builds.append({"name": "Recommended Build", "description": "", "talents": talents})
    return builds


def build_index_links():
    soup = BeautifulSoup(fetch_html(INDEX_URL), "lxml")
    links = {}
    for anchor in soup.select("a[href*='/heroes/'][href*='build-guide']"):
        text = clean_text(anchor.get_text(" "))
        href = anchor.get("href")
        if text and href:
            links.setdefault(normalize(text), urljoin("https:", href))
    return links


def guide_name_for(hero_key, hero_data):
    mapped = KEY_TO_GUIDE.get(hero_key)
    return mapped or hero_data.get("name", {}).get("en", hero_key)


def main():
    talent_data = load_json(ROOT / "hots_trilingual_talents.json")
    zh_tw_data = load_json(ROOT / "hots_heroes_data_zh-tw.json")
    links = build_index_links()
    output = {}
    missing = []

    for hero_key, hero_data in talent_data.items():
        if hero_key.startswith("_"):
            continue
        guide_name = guide_name_for(hero_key, hero_data)
        url = links.get(normalize(guide_name)) or links.get(normalize(hero_data.get("name", {}).get("en", hero_key)))
        if not url:
            missing.append(hero_key)
            url = zh_tw_data.get(hero_key, {}).get("url", "")
        guide = {
            "url": url,
            "pros_and_cons": {"strengths": [], "weaknesses": []},
            "builds": fallback_builds(hero_key, zh_tw_data, talent_data),
            "explanations": {"overview": "", "tips_and_tricks": []},
        }
        if url:
            try:
                soup = BeautifulSoup(fetch_html(url), "lxml")
                guide["pros_and_cons"] = {
                    "strengths": parse_strengths(soup),
                    "weaknesses": parse_weaknesses(soup),
                }
                guide["explanations"] = {
                    "overview": section_paragraph_text(soup, "overview", limit=2),
                    "tips_and_tricks": parse_tips(soup),
                }
                builds = parse_builds(soup)
                if builds:
                    guide["builds"] = builds
            except Exception as exc:
                print(f"WARN {hero_key}: {exc}")
        output[hero_key] = guide
        print(f"{hero_key}: {len(guide['pros_and_cons']['strengths'])} strengths, {len(guide['builds'])} builds")

    write_json(OUT_FILE, output)
    print(f"Wrote {OUT_FILE}")
    if missing:
        print("Missing links:", ", ".join(missing))


if __name__ == "__main__":
    main()
