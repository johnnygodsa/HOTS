use serde::Serialize;
use serde_json::Value;
use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};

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

fn app_root() -> PathBuf {
    let cwd = std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."));
    if cwd.join("hots_trilingual_talents.json").exists() {
        return cwd;
    }
    if let Some(parent) = cwd.parent() {
        if parent.join("hots_trilingual_talents.json").exists() {
            return parent.to_path_buf();
        }
    }
    cwd
}

fn load_json(path: &Path) -> Value {
    let text = fs::read_to_string(path).unwrap_or_else(|_| "{}".to_string());
    serde_json::from_str(&text).unwrap_or(Value::Object(Default::default()))
}

fn icon_map(talents: &Value, guide_tw: &Value) -> HashMap<String, String> {
    let mut m = HashMap::new();
    let Some(guides) = guide_tw.as_object() else {
        return m;
    };
    for (hero_key, g) in guides {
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
                let slot = format!("{}|{}|{}", hero_key, bi, ti);
                if let Some(icon) = find_icon_by_tw(talents, hero_key, lvl, rec_tw) {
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

#[tauri::command]
fn list_heroes(lang: String) -> Vec<HeroSummary> {
    let root = app_root();
    let talents = load_json(&root.join("hots_trilingual_talents.json"));
    let mut rows = vec![];
    if let Some(obj) = talents.as_object() {
        for (k, v) in obj {
            if k.starts_with('_') {
                continue;
            }
            let name = localized_name(&talents, k, &lang);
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
fn get_hero_detail(key: String, lang: String) -> Option<HeroDetail> {
    let root = app_root();
    let talents = load_json(&root.join("hots_trilingual_talents.json"));
    let guide_tw = load_json(&root.join("hots_heroes_data_zh-tw.json"));
    let guide_cn = load_json(&root.join("hots_heroes_data_zh-cn.json"));
    let icon_slots = icon_map(&talents, &guide_tw);

    let guide = if lang == "zh-cn" { &guide_cn } else { &guide_tw };
    let hero = guide.get(&key)?;

    let pc = hero.get("pros_and_cons");
    let ex = hero.get("explanations");
    let strengths = pc.and_then(|x| x.get("strengths")).and_then(Value::as_str).unwrap_or("").to_string();
    let weaknesses = pc.and_then(|x| x.get("weaknesses")).and_then(Value::as_str).unwrap_or("").to_string();
    let overview = ex.and_then(|x| x.get("overview")).and_then(Value::as_str).unwrap_or("").to_string();
    let tips = ex.and_then(|x| x.get("tips_and_tricks")).and_then(Value::as_str).unwrap_or("").to_string();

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
                    let recommended = map_talent_name(&talents, &key, &level, &recommended_raw, &lang);
                    let situational = t
                        .get("situational")
                        .and_then(Value::as_array)
                        .map(|arr| {
                            arr.iter()
                                .filter_map(Value::as_str)
                                .map(|s| map_talent_name(&talents, &key, &level, s, &lang))
                                .collect::<Vec<_>>()
                        })
                        .unwrap_or_default();
                    tiers.push(TalentTier {
                        level,
                        recommended,
                        situational,
                        icon: icon_slots.get(&slot).cloned().unwrap_or_default(),
                    });
                }
            }
            builds_out.push(BuildView { name, description, talents: tiers });
        }
    }

    Some(HeroDetail {
        key: key.clone(),
        name: localized_name(&talents, &key, &lang),
        strengths,
        weaknesses,
        overview,
        tips,
        builds: builds_out,
    })
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![list_heroes, get_hero_detail])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
