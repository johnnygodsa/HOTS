use eframe::egui;
use serde_json::Value;
use std::fs;

#[derive(Clone)]
struct HeroRow {
    key: String,
    name: String,
    role: String,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Lang {
    ZhTw,
    ZhCn,
}

impl Lang {
    fn code(self) -> &'static str {
        match self {
            Lang::ZhTw => "zh-tw",
            Lang::ZhCn => "zh-cn",
        }
    }
    fn label(self) -> &'static str {
        match self {
            Lang::ZhTw => "繁中",
            Lang::ZhCn => "简中",
        }
    }
}

struct App {
    talents: Value,
    guides_tw: Value,
    guides_cn: Value,
    heroes: Vec<HeroRow>,
    lang: Lang,
    search: String,
    selected: Option<String>,
}

fn load_json(path: &str) -> Value {
    let text = fs::read_to_string(path).unwrap_or_else(|_| "{}".to_string());
    serde_json::from_str(&text).unwrap_or(Value::Object(Default::default()))
}

impl App {
    fn new() -> Self {
        let talents = load_json("hots_trilingual_talents.json");
        let guides_tw = load_json("hots_heroes_data_zh-tw.json");
        let guides_cn = load_json("hots_heroes_data_zh-cn.json");

        let mut heroes = vec![];
        if let Some(obj) = talents.as_object() {
            for (k, v) in obj {
                if k.starts_with('_') {
                    continue;
                }
                let name = v
                    .get("name")
                    .and_then(|n| n.get("zh-tw"))
                    .and_then(Value::as_str)
                    .unwrap_or(k)
                    .to_string();
                let role = v.get("role").and_then(Value::as_str).unwrap_or("").to_string();
                heroes.push(HeroRow {
                    key: k.to_string(),
                    name,
                    role,
                });
            }
        }
        heroes.sort_by(|a, b| a.name.cmp(&b.name));

        Self {
            talents,
            guides_tw,
            guides_cn,
            heroes,
            lang: Lang::ZhTw,
            search: String::new(),
            selected: None,
        }
    }

    fn guide_for(&self, key: &str) -> Option<&Value> {
        let g = match self.lang {
            Lang::ZhTw => &self.guides_tw,
            Lang::ZhCn => &self.guides_cn,
        };
        g.get(key)
    }

    fn localized_name(&self, key: &str) -> String {
        self.talents
            .get(key)
            .and_then(|h| h.get("name"))
            .and_then(|n| n.get(self.lang.code()))
            .and_then(Value::as_str)
            .unwrap_or(key)
            .to_string()
    }

    fn talent_name(&self, hero_key: &str, tier_level: &str, talent_name_in_guide: &str) -> String {
        let Some(level_num) = tier_level.chars().filter(|c| c.is_ascii_digit()).collect::<String>().parse::<u32>().ok() else {
            return talent_name_in_guide.to_string();
        };
        let level_key = format!("level{}", level_num);
        let talents = self
            .talents
            .get(hero_key)
            .and_then(|h| h.get("talents"))
            .and_then(|t| t.get(level_key))
            .and_then(Value::as_array);
        if let Some(arr) = talents {
            for t in arr {
                let tw = t.get("name").and_then(|n| n.get("zh-tw")).and_then(Value::as_str).unwrap_or("");
                let cn = t.get("name").and_then(|n| n.get("zh-cn")).and_then(Value::as_str).unwrap_or("");
                if tw == talent_name_in_guide || cn == talent_name_in_guide {
                    let ln = t
                        .get("name")
                        .and_then(|n| n.get(self.lang.code()))
                        .and_then(Value::as_str)
                        .unwrap_or(talent_name_in_guide);
                    return ln.to_string();
                }
            }
        }
        talent_name_in_guide.to_string()
    }
}

impl eframe::App for App {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        egui::TopBottomPanel::top("top").show(ctx, |ui| {
            ui.horizontal(|ui| {
                ui.heading("HOTS Modern Rust");
                ui.separator();
                for lang in [Lang::ZhTw, Lang::ZhCn] {
                    let selected = self.lang == lang;
                    if ui.selectable_label(selected, lang.label()).clicked() {
                        self.lang = lang;
                    }
                }
                ui.separator();
                ui.label("搜尋:");
                ui.text_edit_singleline(&mut self.search);
            });
        });

        egui::SidePanel::left("heroes").resizable(true).show(ctx, |ui| {
            ui.heading("英雄");
            ui.separator();
            egui::ScrollArea::vertical().show(ui, |ui| {
                let q = self.search.trim().to_lowercase();
                for h in &self.heroes {
                    let display = self.localized_name(&h.key);
                    if !q.is_empty() {
                        let hay = format!("{} {} {}", h.key, h.name, display).to_lowercase();
                        if !hay.contains(&q) {
                            continue;
                        }
                    }
                    let selected = self.selected.as_deref() == Some(&h.key);
                    if ui
                        .selectable_label(selected, format!("{}  ({})", display, h.role))
                        .clicked()
                    {
                        self.selected = Some(h.key.clone());
                    }
                }
            });
        });

        egui::CentralPanel::default().show(ctx, |ui| {
            let Some(key) = self.selected.clone() else {
                ui.label("請先從左側選擇英雄。");
                return;
            };

            ui.heading(self.localized_name(&key));
            ui.separator();

            if let Some(guide) = self.guide_for(&key) {
                if let Some(pc) = guide.get("pros_and_cons") {
                    let pros = pc.get("strengths").and_then(Value::as_str).unwrap_or("");
                    let cons = pc.get("weaknesses").and_then(Value::as_str).unwrap_or("");
                    ui.collapsing("優缺點", |ui| {
                        ui.label("優點:");
                        ui.label(pros);
                        ui.separator();
                        ui.label("缺點:");
                        ui.label(cons);
                    });
                }

                if let Some(ex) = guide.get("explanations") {
                    let overview = ex.get("overview").and_then(Value::as_str).unwrap_or("");
                    let tips = ex.get("tips_and_tricks").and_then(Value::as_str).unwrap_or("");
                    ui.collapsing("概述與技巧", |ui| {
                        ui.label("概述:");
                        ui.label(overview);
                        ui.separator();
                        ui.label("技巧:");
                        ui.label(tips);
                    });
                }

                if let Some(builds) = guide.get("builds").and_then(Value::as_array) {
                    ui.separator();
                    ui.heading("推薦流派");
                    for b in builds {
                        let bname = b.get("name").and_then(Value::as_str).unwrap_or("Build");
                        let bdesc = b.get("description").and_then(Value::as_str).unwrap_or("");
                        ui.collapsing(bname, |ui| {
                            if !bdesc.is_empty() {
                                ui.label(bdesc);
                                ui.separator();
                            }
                            if let Some(tiers) = b.get("talents").and_then(Value::as_array) {
                                for t in tiers {
                                    let lvl = t.get("level").and_then(Value::as_str).unwrap_or("");
                                    let rec = t.get("recommended").and_then(Value::as_str).unwrap_or("");
                                    let rec_name = self.talent_name(&key, lvl, rec);
                                    ui.label(format!("{}: {}", lvl, rec_name));
                                    if let Some(situational) = t.get("situational").and_then(Value::as_array) {
                                        let mut alt = vec![];
                                        for s in situational {
                                            if let Some(ss) = s.as_str() {
                                                alt.push(self.talent_name(&key, lvl, ss));
                                            }
                                        }
                                        if !alt.is_empty() {
                                            ui.small(format!("情境: {}", alt.join(" / ")));
                                        }
                                    }
                                }
                            }
                        });
                    }
                }
            } else {
                ui.label("找不到該英雄攻略資料。");
            }
        });
    }
}

fn main() -> eframe::Result<()> {
    let native_options = eframe::NativeOptions::default();
    eframe::run_native(
        "HOTS Modern Rust",
        native_options,
        Box::new(|_cc| Ok(Box::new(App::new()))),
    )
}
