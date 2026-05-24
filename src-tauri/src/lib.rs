use base64::Engine;
use include_dir::{include_dir, Dir};
use serde::Serialize;
use serde_json::Value;
use std::collections::HashMap;

static ICONS_DIR: Dir<'_> = include_dir!("$CARGO_MANIFEST_DIR/../heroes-images-master/abilitytalents");
static PORTRAITS_DIR: Dir<'_> = include_dir!("$CARGO_MANIFEST_DIR/../heroes-images-master/heroportraits");
static TALENTS_JSON: &str = include_str!("../../hots_trilingual_talents.json");
static GUIDE_TW_JSON: &str = include_str!("../../hots_heroes_data_zh-tw.json");
static GUIDE_CN_JSON: &str = include_str!("../../hots_heroes_data_zh-cn.json");

#[derive(Serialize, Clone)]
struct HeroSummary {
    key: String,
    name: String,
    role: String,
    franchise: String,
    tier_general: String,
    tier_master: String,
    tier_aram: String,
    tier_quick_match: String,
}

#[derive(Serialize)]
struct TalentTier {
    level: String,
    recommended: String,
    situational: Vec<String>,
    icon: String,
}

#[derive(Serialize)]
struct BuildView {
    name: String,
    description: String,
    talents: Vec<TalentTier>,
}

#[derive(Serialize)]
struct HeroDetail {
    key: String,
    name: String,
    strengths: String,
    weaknesses: String,
    overview: String,
    tips: String,
    builds: Vec<BuildView>,
}

#[derive(Default)]
struct AppState {
    talents: Value,
    guide_tw: Value,
    guide_cn: Value,
    icon_slots: HashMap<String, String>,
    icon_cache: HashMap<String, String>,
    portrait_cache: HashMap<String, String>,
}

fn parse_json(text: &str) -> Value {
    serde_json::from_str(text).unwrap_or(Value::Object(Default::default()))
}

fn icon_map(talents: &Value, guide_tw: &Value) -> HashMap<String, String> {
    let mut m = HashMap::new();
    let Some(talent_heroes) = talents.as_object() else {
        return m;
    };
    for (talent_key, hero_data) in talent_heroes {
        if talent_key.starts_with('_') {
            continue;
        }
        let Some(guide_key) = guide_key_for(guide_tw, hero_data, talent_key) else {
            continue;
        };
        let Some(g) = guide_tw.get(&guide_key) else {
            continue;
        };
        let Some(builds) = g.get("builds").and_then(Value::as_array) else {
            continue;
        };
        for (bi, b) in builds.iter().enumerate() {
            let Some(tiers) = b.get("talents").and_then(Value::as_array) else {
                continue;
            };
            for (ti, t) in tiers.iter().enumerate() {
                let lvl = t.get("level").and_then(Value::as_str).unwrap_or("");
                let rec_tw = t.get("recommended").and_then(Value::as_str).unwrap_or("");
                let slot = format!("{}|{}|{}", talent_key, bi, ti);
                if let Some(icon) = find_icon_by_tw(talents, talent_key, lvl, rec_tw) {
                    m.insert(slot, icon);
                }
            }
        }
    }
    m
}

fn find_icon_by_tw(talents: &Value, hero_key: &str, level_raw: &str, name_tw: &str) -> Option<String> {
    let level_num: String = level_raw.chars().filter(|c| c.is_ascii_digit()).collect();
    if level_num.is_empty() {
        return None;
    }
    let level_key = format!("level{}", level_num);
    let arr = talents.get(hero_key)?.get("talents")?.get(level_key)?.as_array()?;
    for t in arr {
        let tw = t
            .get("name")
            .and_then(|n| n.get("zh-tw"))
            .and_then(Value::as_str)
            .unwrap_or("");
        if tw == name_tw {
            return t.get("icon").and_then(Value::as_str).map(|s| s.to_string());
        }
    }
    None
}

fn localized_name(talents: &Value, key: &str, lang: &str) -> String {
    talents
        .get(key)
        .and_then(|h| h.get("name"))
        .and_then(|n| n.get(lang))
        .and_then(Value::as_str)
        .unwrap_or(key)
        .to_string()
}

fn normalize_key(value: &str) -> String {
    value
        .chars()
        .filter(|c| c.is_ascii_alphanumeric())
        .flat_map(|c| c.to_lowercase())
        .collect()
}

fn explicit_guide_key(talent_key: &str) -> Option<&'static str> {
    match talent_key {
        "Amazon" => Some("Cassia"),
        "Barbarian" => Some("Sonya"),
        "Butcher" => Some("The Butcher"),
        "Crusader" => Some("Johanna"),
        "DemonHunter" => Some("Valla"),
        "Dryad" => Some("Lunara"),
        "DVa" => Some("Dva"),
        "FaerieDragon" => Some("Brightwing"),
        "Firebat" => Some("Blaze"),
        "KelThuzad" => Some("Kel Thuzad"),
        "L90ETC" => Some("E T C"),
        "LiLi" => Some("Li Li"),
        "LostVikings" => Some("The Lost Vikings"),
        "MalGanis" => Some("Malganis"),
        "Medic" => Some("Lt Morales"),
        "MeiOW" => Some("Mei"),
        "Monk" => Some("Kharazim"),
        "Necromancer" => Some("Xul"),
        "NexusHunter" => Some("Qhira"),
        "SgtHammer" => Some("Sgt Hammer"),
        "Tinker" => Some("Gazlowe"),
        "WitchDoctor" => Some("Nazeebo"),
        "Wizard" => Some("Li Ming"),
        _ => None,
    }
}

fn guide_key_for(guides: &Value, hero_data: &Value, talent_key: &str) -> Option<String> {
    if guides.get(talent_key).is_some() {
        return Some(talent_key.to_string());
    }
    if let Some(mapped) = explicit_guide_key(talent_key) {
        if guides.get(mapped).is_some() {
            return Some(mapped.to_string());
        }
    }

    let guide_keys = guides.as_object()?;
    let candidates = [
        hero_data.get("hyperlinkId").and_then(Value::as_str),
        hero_data.get("name").and_then(|n| n.get("en")).and_then(Value::as_str),
        Some(talent_key),
    ];
    for candidate in candidates.into_iter().flatten() {
        let normalized = normalize_key(candidate);
        if let Some((key, _)) = guide_keys
            .iter()
            .find(|(guide_key, _)| normalize_key(guide_key) == normalized)
        {
            return Some(key.clone());
        }
    }
    None
}

fn map_talent_name(talents: &Value, hero_key: &str, lvl: &str, raw: &str, lang: &str) -> String {
    let level_num: String = lvl.chars().filter(|c| c.is_ascii_digit()).collect();
    if level_num.is_empty() {
        return raw.to_string();
    }
    let level_key = format!("level{}", level_num);
    let Some(arr) = talents
        .get(hero_key)
        .and_then(|h| h.get("talents"))
        .and_then(|t| t.get(level_key))
        .and_then(Value::as_array)
    else {
        return raw.to_string();
    };

    for t in arr {
        let tw = t
            .get("name")
            .and_then(|n| n.get("zh-tw"))
            .and_then(Value::as_str)
            .unwrap_or("");
        let cn = t
            .get("name")
            .and_then(|n| n.get("zh-cn"))
            .and_then(Value::as_str)
            .unwrap_or("");
        if tw == raw || cn == raw {
            return t
                .get("name")
                .and_then(|n| n.get(lang))
                .and_then(Value::as_str)
                .unwrap_or(raw)
                .to_string();
        }
    }
    raw.to_string()
}

fn value_to_text(v: Option<&Value>) -> String {
    match v {
        Some(Value::String(s)) => s.clone(),
        Some(Value::Array(arr)) => {
            let parts = arr
                .iter()
                .filter_map(|x| match x {
                    Value::String(s) => Some(s.trim().to_string()),
                    _ => None,
                })
                .filter(|s| !s.is_empty())
                .collect::<Vec<_>>();
            parts.join("\n")
        }
        _ => String::new(),
    }
}

fn init_state() -> AppState {
    let talents = parse_json(TALENTS_JSON);
    let guide_tw = parse_json(GUIDE_TW_JSON);
    let guide_cn = parse_json(GUIDE_CN_JSON);
    let icon_slots = icon_map(&talents, &guide_tw);

    AppState {
        talents,
        guide_tw,
        guide_cn,
        icon_slots,
        icon_cache: HashMap::new(),
        portrait_cache: HashMap::new(),
    }
}

fn portrait_candidates(hero_key: &str) -> Vec<String> {
    let stem = match hero_key {
        "Amazon" => "amazon".to_string(),
        "Greymane" => "genngreymane".to_string(),
        "NexusHunter" => "nexushunter".to_string(),
        "Tinker" => "gazlowe".to_string(),
        "Crusader" => "johanna".to_string(),
        "Dryad" => "lunara".to_string(),
        _ => hero_key.to_lowercase(),
    };
    vec![
        format!("ui_targetportrait_hero_{stem}.png"),
        format!("storm_ui_glues_draft_portrait_{stem}.png"),
        format!("storm_ui_ingame_heroselect_btn_{stem}.png"),
    ]
}

#[tauri::command]
fn list_heroes(state: tauri::State<'_, std::sync::Mutex<AppState>>, lang: String) -> Vec<HeroSummary> {
    let st = state.lock().expect("state lock");
    let talents = &st.talents;

    let mut rows = vec![];
    if let Some(obj) = talents.as_object() {
        for (k, v) in obj {
            if k.starts_with('_') {
                continue;
            }
            let name = localized_name(talents, k, &lang);
            let role = v.get("role").and_then(Value::as_str).unwrap_or("").to_string();
            let franchise = v.get("franchise").and_then(Value::as_str).unwrap_or("").to_string();
            let tiers = v.get("tiers");
            rows.push(HeroSummary {
                key: k.clone(),
                name,
                role,
                franchise,
                tier_general: tiers.and_then(|t| t.get("general")).and_then(Value::as_str).unwrap_or("").to_string(),
                tier_master: tiers.and_then(|t| t.get("master")).and_then(Value::as_str).unwrap_or("").to_string(),
                tier_aram: tiers.and_then(|t| t.get("aram")).and_then(Value::as_str).unwrap_or("").to_string(),
                tier_quick_match: tiers.and_then(|t| t.get("quick_match")).and_then(Value::as_str).unwrap_or("").to_string(),
            });
        }
    }
    rows.sort_by(|a, b| a.name.cmp(&b.name));
    rows
}

#[tauri::command]
fn get_hero_detail(state: tauri::State<'_, std::sync::Mutex<AppState>>, key: String, lang: String) -> Option<HeroDetail> {
    let st = state.lock().expect("state lock");
    let talents = &st.talents;
    let hero_data = talents.get(&key)?;
    let guide = if lang == "zh-cn" { &st.guide_cn } else { &st.guide_tw };
    let guide_key = guide_key_for(guide, hero_data, &key)
        .or_else(|| guide_key_for(&st.guide_tw, hero_data, &key))?;
    let hero = guide.get(&guide_key)?;

    let pc = hero.get("pros_and_cons");
    let ex = hero.get("explanations");
    let strengths = value_to_text(pc.and_then(|x| x.get("strengths")));
    let weaknesses = value_to_text(pc.and_then(|x| x.get("weaknesses")));
    let overview = value_to_text(ex.and_then(|x| x.get("overview")));
    let tips = value_to_text(ex.and_then(|x| x.get("tips_and_tricks")));

    let mut builds_out = vec![];
    if let Some(builds) = hero.get("builds").and_then(Value::as_array) {
        for (bi, b) in builds.iter().enumerate() {
            let name = b.get("name").and_then(Value::as_str).unwrap_or("Build").to_string();
            let description = b.get("description").and_then(Value::as_str).unwrap_or("").to_string();
            let mut tiers = vec![];
            if let Some(ts) = b.get("talents").and_then(Value::as_array) {
                for (ti, t) in ts.iter().enumerate() {
                    let slot = format!("{}|{}|{}", key, bi, ti);
                    let level = t.get("level").and_then(Value::as_str).unwrap_or("").to_string();
                    let recommended_raw = t.get("recommended").and_then(Value::as_str).unwrap_or("").to_string();
                    let recommended = map_talent_name(talents, &key, &level, &recommended_raw, &lang);
                    let situational = t
                        .get("situational")
                        .and_then(Value::as_array)
                        .map(|arr| {
                            arr.iter()
                                .filter_map(Value::as_str)
                                .map(|s| map_talent_name(talents, &key, &level, s, &lang))
                                .collect::<Vec<_>>()
                        })
                        .unwrap_or_default();
                    tiers.push(TalentTier {
                        level,
                        recommended,
                        situational,
                        icon: st.icon_slots.get(&slot).cloned().unwrap_or_default(),
                    });
                }
            }
            builds_out.push(BuildView { name, description, talents: tiers });
        }
    }

    Some(HeroDetail {
        key: key.clone(),
        name: localized_name(talents, &key, &lang),
        strengths,
        weaknesses,
        overview,
        tips,
        builds: builds_out,
    })
}

#[tauri::command]
fn get_icon_data_url(state: tauri::State<'_, std::sync::Mutex<AppState>>, icon: String) -> Option<String> {
    if icon.trim().is_empty() {
        return None;
    }
    let mut st = state.lock().expect("state lock");
    if let Some(cached) = st.icon_cache.get(&icon) {
        return Some(cached.clone());
    }
    let file = ICONS_DIR.get_file(&icon)?;
    let encoded = base64::engine::general_purpose::STANDARD.encode(file.contents());
    let url = format!("data:image/png;base64,{}", encoded);
    st.icon_cache.insert(icon.clone(), url.clone());
    Some(url)
}

#[tauri::command]
fn get_portrait_data_url(
    state: tauri::State<'_, std::sync::Mutex<AppState>>,
    hero_key: String,
) -> Option<String> {
    let mut st = state.lock().expect("state lock");
    if let Some(cached) = st.portrait_cache.get(&hero_key) {
        return Some(cached.clone());
    }
    for file_name in portrait_candidates(&hero_key) {
        if let Some(file) = PORTRAITS_DIR.get_file(&file_name) {
            let encoded = base64::engine::general_purpose::STANDARD.encode(file.contents());
            let url = format!("data:image/png;base64,{}", encoded);
            st.portrait_cache.insert(hero_key.clone(), url.clone());
            return Some(url);
        }
    }
    None
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .manage(std::sync::Mutex::new(init_state()))
        .invoke_handler(tauri::generate_handler![
            list_heroes,
            get_hero_detail,
            get_icon_data_url,
            get_portrait_data_url
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
