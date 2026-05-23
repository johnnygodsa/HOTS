import html
import json
import os
import re
import sys
import webbrowser
from dataclasses import dataclass

from PyQt6.QtCore import QRect, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QColor,
    QCursor,
    QFont,
    QFontDatabase,
    QFontMetrics,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QStackedWidget,
    QToolButton,
    QToolTip,
    QVBoxLayout,
    QWidget,
)


DEFAULT_LANG = "zh-tw"
LANG_OPTIONS = [
    ("zh-tw", "繁中"),
    ("zh-cn", "简中"),
    ("en", "EN"),
]

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PORTRAIT_DIR = os.path.join(BASE_DIR, "heroes-images-master", "heroportraits")
ABILITY_DIR = os.path.join(BASE_DIR, "heroes-images-master", "abilitytalents")
TALENT_JSON = os.path.join(BASE_DIR, "hots_trilingual_talents.json")
DATA_JSONS = {
    "zh-tw": os.path.join(BASE_DIR, "hots_heroes_data_zh-tw.json"),
    "zh-cn": os.path.join(BASE_DIR, "hots_heroes_data_zh-cn.json"),
    "en": os.path.join(BASE_DIR, "hots_heroes_data_en.json"),
}
FONT_FILES = {
    "zh-tw": r"C:\WINDOWS\Fonts\msjh.ttc",
    "zh-cn": r"C:\WINDOWS\Fonts\msyh.ttc",
    "en": r"C:\WINDOWS\Fonts\bahnschrift.ttf",
}
FONT_FAMILIES = {
    "zh-tw": "Microsoft JhengHei UI",
    "zh-cn": "Microsoft YaHei UI",
    "en": "Bahnschrift",
}

APP_W, APP_H = 1220, 790
TILE_W, TILE_H = 132, 162

BG = "#101114"
SURFACE = "#181a20"
SURFACE_2 = "#20232b"
SURFACE_3 = "#262a34"
TEXT = "#f1f4f8"
MUTED = "#aab2c0"
FAINT = "#707987"
LINE = "#333944"
ACCENT = "#2dd4bf"
GOLD = "#f5c25f"
GREEN = "#6bd17f"
RED = "#f06d6d"

ROLE_COLORS = {
    "TANK": "#4f8cff",
    "BRUISER": "#d9903d",
    "MELEE ASSASSIN": "#ef6f45",
    "RANGED ASSASSIN": "#dd4e64",
    "HEALER": "#39b97a",
    "SUPPORT": "#9b7ae5",
    "": "#71798a",
}

ROLE_ORDER = [
    "TANK",
    "BRUISER",
    "MELEE ASSASSIN",
    "RANGED ASSASSIN",
    "HEALER",
    "SUPPORT",
]

FRANCHISES = [
    ("Warcraft", "魔獸"),
    ("StarCraft", "星海"),
    ("Diablo", "暗黑"),
    ("Overwatch", "鬥陣"),
    ("Nexus", "萬象界域"),
]

FRANCHISE_COLORS = {
    "Warcraft": "#4b8bd6",
    "StarCraft": "#6d75e8",
    "Diablo": "#b94b4b",
    "Overwatch": "#d79a36",
    "Nexus": "#49a98f",
}

TIER_COLORS = {
    "S": "#f06d6d",
    "A": "#6bd17f",
    "B": "#5ba7ff",
    "C": "#f5c25f",
    "D": "#b38af2",
    "Unranked": "#707987",
    "": "#707987",
}

TIER_MODES = [
    ("general", "tier_general"),
    ("master", "tier_master"),
    ("aram", "tier_aram"),
    ("quick_match", "tier_quick"),
]

TIER_ORDER = {"S": 0, "A": 1, "B": 2, "C": 3, "D": 4, "Unranked": 5, "": 6}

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

PORTRAIT_ALT = {
    "Amazon": "amazon",
    "Greymane": "genngreymane",
    "NexusHunter": "nexushunter",
    "Tinker": "gazlowe",
    "Crusader": "johanna",
    "Dryad": "lunara",
}

UI_TEXT = {
    "zh-tw": {
        "title": "HOTS 英雄攻略速查",
        "subtitle": "快速搜尋英雄、查看流派，點擊流派可叫出可拖曳浮窗",
        "search": "搜尋英雄、英文名、職責或系列",
        "popular_sort": "熱門排序",
        "clear": "清除",
        "back": "返回英雄列表",
        "compact_overlay": "精簡浮窗",
        "opacity": "透明",
        "scale": "大小",
        "background": "背景",
        "border": "邊框",
        "open_guide": "開啟原始攻略",
        "strengths": "優勢",
        "weaknesses": "弱點",
        "tips": "技巧提示",
        "builds": "推薦流派",
        "empty_builds": "目前沒有流派資料。",
        "show_overlay": "點擊顯示浮窗",
        "heroes_count": "{shown} / {total} 位英雄",
        "tier_count": "{count} 位英雄",
        "unranked": "未分級",
        "tier_general": "綜合",
        "tier_master": "排名",
        "tier_aram": "單中",
        "tier_quick": "快速",
        "build_number": "流派 {index}",
    },
    "zh-cn": {
        "title": "HOTS 英雄攻略速查",
        "subtitle": "快速搜索英雄、查看流派，点击流派可叫出可拖拽浮窗",
        "search": "搜索英雄、英文名、职责或系列",
        "popular_sort": "热门排序",
        "clear": "清除",
        "back": "返回英雄列表",
        "compact_overlay": "精简浮窗",
        "opacity": "透明",
        "scale": "大小",
        "background": "背景",
        "border": "边框",
        "open_guide": "打开原始攻略",
        "strengths": "优势",
        "weaknesses": "劣势",
        "tips": "技巧提示",
        "builds": "推荐流派",
        "empty_builds": "目前没有流派资料。",
        "show_overlay": "点击显示浮窗",
        "heroes_count": "{shown} / {total} 位英雄",
        "tier_count": "{count} 位英雄",
        "unranked": "未分级",
        "tier_general": "综合",
        "tier_master": "排名",
        "tier_aram": "单中",
        "tier_quick": "快速",
        "build_number": "流派 {index}",
    },
    "en": {
        "title": "HOTS Hero Guide",
        "subtitle": "Search heroes, inspect builds, and open a draggable build overlay",
        "search": "Search hero, English name, role, or universe",
        "popular_sort": "Popular Sort",
        "clear": "Clear",
        "back": "Back to Heroes",
        "compact_overlay": "Compact overlay",
        "opacity": "Opacity",
        "scale": "Size",
        "background": "Background",
        "border": "Border",
        "open_guide": "Open source guide",
        "strengths": "Strengths",
        "weaknesses": "Weaknesses",
        "tips": "Tips",
        "builds": "Recommended Builds",
        "empty_builds": "No build data available.",
        "show_overlay": "Click to show overlay",
        "heroes_count": "{shown} / {total} heroes",
        "tier_count": "{count} heroes",
        "unranked": "Unranked",
        "tier_general": "Overall",
        "tier_master": "Ranked",
        "tier_aram": "ARAM",
        "tier_quick": "Quick",
        "build_number": "Build {index}",
    },
}

FRANCHISE_LABELS = {
    "zh-tw": {
        "Warcraft": "魔獸",
        "StarCraft": "星海",
        "Diablo": "暗黑",
        "Overwatch": "鬥陣",
        "Nexus": "萬象界域",
    },
    "zh-cn": {
        "Warcraft": "魔兽",
        "StarCraft": "星际",
        "Diablo": "暗黑",
        "Overwatch": "守望",
        "Nexus": "时空枢纽",
    },
    "en": {
        "Warcraft": "Warcraft",
        "StarCraft": "StarCraft",
        "Diablo": "Diablo",
        "Overwatch": "Overwatch",
        "Nexus": "Nexus",
    },
}


def load_json(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def normalize_query(value):
    value = clean_text(value).lower()
    return re.sub(r"[\s\-_·.。:：'’\[\]【】()（）]+", "", value)


def clean_text(value):
    if value is None:
        return ""
    text = str(value)
    text = html.unescape(text)
    text = re.sub(r"<n\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</?c\b[^>]*>", "", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"~~[^~]*~~", "", text)
    text = text.replace("\r", "\n")
    text = re.sub(r"[\t\u00a0\u3000]+", " ", text)
    text = re.sub(r" {2,}", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"(?<=[\u4e00-\u9fff]) (?=[\u4e00-\u9fff])", "", text)
    text = re.sub(r"\s+([，。！？、：；）】》])", r"\1", text)
    text = re.sub(r"([（【《])\s+", r"\1", text)
    return text.strip()


def rich_text(value, hero_colors=None):
    text = html.escape(clean_text(value)).replace("\n", "<br>")
    if hero_colors:
        for name, color in sorted(hero_colors.items(), key=lambda x: len(x[0]), reverse=True):
            if not name:
                continue
            safe_name = html.escape(name)
            text = text.replace(
                safe_name,
                f'<span style="color:{color}; font-weight:700;">{safe_name}</span>',
            )
    return text


def portrait_path(key):
    stem = PORTRAIT_ALT.get(key, key.lower())
    candidates = [
        f"ui_targetportrait_hero_{stem}.png",
        f"storm_ui_glues_draft_portrait_{stem}.png",
        f"storm_ui_ingame_heroselect_btn_{stem}.png",
    ]
    for name in candidates:
        path = os.path.join(PORTRAIT_DIR, name)
        if os.path.exists(path):
            return path
    return None


@dataclass(frozen=True)
class Hero:
    key: str
    name: str
    name_en: str
    role: str
    role_label: str
    franchise: str
    tiers: dict
    guide_key: str
    search: str


class DataStore:
    def __init__(self):
        self.talents = load_json(TALENT_JSON)
        self.guides_by_lang = {
            lang: load_json(path)
            for lang, path in DATA_JSONS.items()
            if os.path.exists(path)
        }
        self.guides = self.guides_by_lang.get(DEFAULT_LANG, {})
        self.roles = self.talents.get("_roles", {})
        self.heroes = self._build_heroes(DEFAULT_LANG)
        self.hero_colors = {
            name: ROLE_COLORS.get(hero.get("role", ""), ROLE_COLORS[""])
            for hero in self.talents.values()
            if isinstance(hero, dict)
            for name in hero.get("name", {}).values()
        }

    def _guide_key_for(self, key):
        mapped = KEY_TO_GUIDE.get(key, key)
        if mapped in self.guides:
            return mapped
        if key in self.guides:
            return key
        return ""

    def _build_heroes(self, lang):
        heroes = []
        for key, data in self.talents.items():
            if key.startswith("_"):
                continue
            role = data.get("role", "")
            role_label = self.roles.get(role, {}).get(lang) or self.roles.get(role, {}).get(DEFAULT_LANG, role)
            name = data.get("name", {}).get(lang) or data.get("name", {}).get(DEFAULT_LANG, key)
            name_en = data.get("name", {}).get("en", key)
            franchise = data.get("franchise", "")
            guide_key = self._guide_key_for(key)
            search = normalize_query(" ".join([key, name, name_en, role_label, franchise]))
            heroes.append(
                Hero(
                    key=key,
                    name=name,
                    name_en=name_en,
                    role=role,
                    role_label=role_label,
                    franchise=franchise,
                    tiers=data.get("tiers", {}),
                    guide_key=guide_key,
                    search=search,
                )
            )
        return sorted(heroes, key=lambda h: h.name)

    def heroes_for(self, lang):
        self.heroes = self._build_heroes(lang)
        return self.heroes

    def hero_data(self, key):
        return self.talents.get(key, {})

    def guide(self, hero):
        return self.guide_for(hero, DEFAULT_LANG)

    def guide_for(self, hero, lang):
        guides = self.guides_by_lang.get(lang) or self.guides_by_lang.get(DEFAULT_LANG, {})
        if hero.key in guides:
            return guides.get(hero.key, {})
        return guides.get(hero.guide_key, {}) if hero.guide_key else {}


class ImageCache:
    def __init__(self):
        self._portrait_cache = {}
        self._icon_cache = {}

    def portrait(self, key, size=88):
        path = portrait_path(key)
        cache_key = ("portrait", path or key, size)
        if cache_key not in self._portrait_cache:
            self._portrait_cache[cache_key] = self._rounded_pixmap(path, size)
        return self._portrait_cache[cache_key]

    def portrait_fit(self, key, size=148):
        path = portrait_path(key)
        cache_key = ("portrait_fit", path or key, size)
        if cache_key not in self._portrait_cache:
            self._portrait_cache[cache_key] = self._fit_pixmap(path, size)
        return self._portrait_cache[cache_key]

    def icon(self, icon_name, size=32):
        path = os.path.join(ABILITY_DIR, icon_name or "")
        cache_key = ("icon", path, size)
        if cache_key not in self._icon_cache:
            if os.path.exists(path):
                pix = QPixmap(path).scaled(
                    size,
                    size,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            else:
                pix = self._placeholder(size)
            self._icon_cache[cache_key] = pix
        return self._icon_cache[cache_key]

    def _placeholder(self, size):
        pix = QPixmap(size, size)
        pix.fill(QColor("#3a3f4b"))
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor(ACCENT), 2))
        painter.drawEllipse(4, 4, size - 8, size - 8)
        painter.end()
        return pix

    def _rounded_pixmap(self, path, size):
        if path and os.path.exists(path):
            src = QPixmap(path)
        else:
            src = self._placeholder(size)
        if src.isNull():
            src = self._placeholder(size)
        scaled = src.scaled(
            size,
            size,
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation,
        )
        x = max(0, (scaled.width() - size) // 2)
        y = max(0, (scaled.height() - size) // 2)
        out = QPixmap(size, size)
        out.fill(Qt.GlobalColor.transparent)
        painter = QPainter(out)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        path_clip = QPainterPath()
        path_clip.addRoundedRect(QRectF(0, 0, size, size), 14, 14)
        painter.setClipPath(path_clip)
        painter.drawPixmap(QRect(0, 0, size, size), scaled, QRect(x, y, size, size))
        painter.setClipping(False)
        painter.setPen(QPen(QColor("#d7e5ff"), 1))
        painter.drawRoundedRect(QRectF(0.5, 0.5, size - 1, size - 1), 14, 14)
        painter.end()
        return out

    def _fit_pixmap(self, path, size):
        if path and os.path.exists(path):
            src = QPixmap(path)
        else:
            src = self._placeholder(size)
        if src.isNull():
            src = self._placeholder(size)
        scaled = src.scaled(
            size - 14,
            size - 14,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        out = QPixmap(size, size)
        out.fill(Qt.GlobalColor.transparent)
        painter = QPainter(out)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor(SURFACE_2))
        painter.setPen(QPen(QColor(LINE), 1))
        painter.drawRoundedRect(QRectF(0.5, 0.5, size - 1, size - 1), 12, 12)
        x = (size - scaled.width()) // 2
        y = (size - scaled.height()) // 2
        painter.drawPixmap(x, y, scaled)
        painter.end()
        return out


class TooltipLabel(QLabel):
    def enterEvent(self, event):
        if self.toolTip():
            QToolTip.showText(QCursor.pos(), self.toolTip(), self)
        super().enterEvent(event)


class ColorChipButton(QPushButton):
    def __init__(self, text, color):
        super().__init__(text)
        self.color = QColor(color)
        self.hovered = False
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(38)
        self.setFont(QFont(FONT_FAMILIES[DEFAULT_LANG], 12, QFont.Weight.Bold))

    def enterEvent(self, event):
        self.hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(1.5, 1.5, self.width() - 3, self.height() - 3)
        fill = QColor(self.color)
        if self.hovered:
            fill = fill.lighter(112)
        painter.setBrush(fill)
        painter.setPen(QPen(QColor(GOLD if self.isChecked() else "#101114"), 3 if self.isChecked() else 1.5))
        painter.drawRoundedRect(rect, 7, 7)

        font = self.font()
        font.setPointSize(12)
        font.setBold(True)
        painter.setFont(font)
        metrics = QFontMetrics(font)
        text = self.text()
        text_w = metrics.horizontalAdvance(text)
        x = (self.width() - text_w) / 2
        y = (self.height() + metrics.ascent() - metrics.descent()) / 2
        path = QPainterPath()
        path.addText(x, y, font, text)
        painter.setPen(QPen(QColor(0, 0, 0, 210), 3.2))
        painter.drawPath(path)
        painter.fillPath(path, QColor("#ffffff"))
        painter.end()


class HeroTile(QWidget):
    clicked = pyqtSignal(str)

    def __init__(self, hero, images):
        super().__init__()
        self.hero = hero
        self.tier = ""
        self.setFixedSize(TILE_W, TILE_H)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setObjectName("HeroTile")
        self.setStyleSheet(
            f"""
            #HeroTile {{
                background-color: {SURFACE};
                border: 1px solid {LINE};
                border-radius: 8px;
            }}
            #HeroTile:hover {{
                background-color: {SURFACE_2};
                border-color: {ACCENT};
            }}
            """
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(0)
        color_bar = QFrame()
        color_bar.setFixedWidth(5)
        color_bar.setStyleSheet(f"background-color: {ROLE_COLORS.get(hero.role, ROLE_COLORS[''])}; border-radius: 2px;")
        image = QLabel()
        image.setPixmap(images.portrait(hero.key, 86))
        image.setFixedSize(86, 86)
        image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top.addWidget(color_bar)
        top.addSpacing(8)
        top.addWidget(image)
        top.addStretch()
        layout.addLayout(top)

        self.name_label = QLabel()
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setStyleSheet(f"color: {TEXT}; font-size: 15px; font-weight: 800; background: transparent;")
        self.name_label.setFixedHeight(24)
        layout.addWidget(self.name_label)

        self.meta_label = QLabel()
        self.meta_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.meta_label.setStyleSheet(f"color: {MUTED}; font-size: 14px; background: transparent;")
        self.meta_label.setFixedHeight(20)
        layout.addWidget(self.meta_label)

        self.tier_badge = QLabel(self)
        self.tier_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tier_badge.setGeometry(TILE_W - 39, 10, 28, 22)
        self.tier_badge.hide()
        self.set_hero(hero)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.hero.key)
        super().mousePressEvent(event)

    def set_tier(self, tier):
        self.tier = tier or ""
        if self.tier:
            color = TIER_COLORS.get(self.tier, TIER_COLORS[""])
            self.tier_badge.setText(self.tier)
            self.tier_badge.setStyleSheet(
                f"background-color: {color}; color: #101114; border-radius: 5px; "
                "font-size: 14px; font-weight: 900;"
            )
            self.tier_badge.show()
            self.tier_badge.raise_()
        else:
            self.tier_badge.hide()

    def set_hero(self, hero):
        self.hero = hero
        self.name_label.setText(hero.name)
        self.meta_label.setText(hero.role_label)


class BuildCard(QWidget):
    clicked = pyqtSignal(object)

    def __init__(self, build):
        super().__init__()
        self.build = build
        self.selected = False
        self.hovered = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setObjectName("BuildCard")
        self.accent_bar = QFrame(self)
        self.accent_bar.setObjectName("BuildAccent")
        self.accent_bar.raise_()
        self.set_selected(False)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.build)
        super().mousePressEvent(event)

    def set_selected(self, selected):
        self.selected = selected
        if selected:
            accent = ACCENT
        else:
            accent = "#394150"
        self.accent_bar.setStyleSheet(f"background-color: {accent}; border-radius: 3px;")
        self.accent_bar.setVisible(True)
        bar_w = 8 if self.selected else 5
        self.accent_bar.setGeometry(8, 10, bar_w, max(18, self.height() - 20))
        self.accent_bar.raise_()
        self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        bar_w = 8 if self.selected else 5
        self.accent_bar.setGeometry(8, 10, bar_w, max(18, self.height() - 20))

    def enterEvent(self, event):
        self.hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(1.5, 1.5, self.width() - 3, self.height() - 3)
        bg = QColor("#203034" if self.selected else (SURFACE_2 if self.hovered else SURFACE))
        border = QColor(ACCENT if (self.selected or self.hovered) else "#4a5260")
        painter.setBrush(bg)
        painter.setPen(QPen(border, 4 if self.selected else 2))
        painter.drawRoundedRect(rect, 8, 8)
        painter.end()


class FloatingBuild(QWidget):
    def __init__(self, alpha=92, bg=True, border=True):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.drag_pos = None
        self.alpha = alpha
        self.bg = bg
        self.border = border

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        self.container = QWidget()
        self.container.setObjectName("FloatingBuildContainer")
        self.container.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.layout = QVBoxLayout(self.container)
        self.layout.setContentsMargins(12, 10, 12, 10)
        self.layout.setSpacing(6)
        root.addWidget(self.container)
        self.update_style()

    def update_style(self):
        bg_css = f"background-color: rgba(24, 26, 32, {int(self.alpha * 2.55)});" if self.bg else "background: transparent;"
        border_css = f"border: 1px solid {GOLD};" if self.border else "border: none;"
        self.container.setStyleSheet(
            f"#FloatingBuildContainer {{ {bg_css} {border_css} border-radius: 8px; }}"
        )

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.drag_pos = None
        super().mouseReleaseEvent(event)


class HotsModern(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang = DEFAULT_LANG
        self.data = DataStore()
        self.images = ImageCache()
        self.tiles = {}
        self.active_roles = set()
        self.active_franchises = set()
        self.tier_mode = ""
        self.current_hero = None
        self.current_overlay = None
        self.current_overlay_build = None
        self.selected_build_card = None
        self.overlay_compact = True
        self.overlay_alpha = 92
        self.overlay_scale = 100
        self.overlay_bg = True
        self.overlay_border = True

        self.setWindowTitle("HOTS Modern Guide")
        self.resize(APP_W, APP_H)
        self.setMinimumSize(1060, 690)

        self._load_font()
        self.setStyleSheet(self._style_sheet())
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.grid_page = self._make_grid_page()
        self.detail_page = self._make_detail_page()
        self.stack.addWidget(self.grid_page)
        self.stack.addWidget(self.detail_page)
        self.grid_extras = []
        self._schedule_filter()

    def _load_font(self):
        for path in FONT_FILES.values():
            if os.path.exists(path):
                QFontDatabase.addApplicationFont(path)
        QApplication.setFont(QFont(FONT_FAMILIES.get(self.lang, "Microsoft JhengHei UI"), 12))

    def _font_stack(self):
        if self.lang == "zh-cn":
            return "'Microsoft YaHei UI', 'Microsoft JhengHei UI', sans-serif"
        if self.lang == "en":
            return "'Bahnschrift', 'Microsoft JhengHei UI', 'Microsoft YaHei UI', sans-serif"
        return "'Microsoft JhengHei UI', 'Microsoft YaHei UI', sans-serif"

    def _t(self, key, **kwargs):
        value = UI_TEXT.get(self.lang, UI_TEXT[DEFAULT_LANG]).get(key, UI_TEXT[DEFAULT_LANG].get(key, key))
        return value.format(**kwargs) if kwargs else value

    def _style_sheet(self):
        return f"""
        * {{ font-family: {self._font_stack()}; letter-spacing: 0px; }}
        QMainWindow, QWidget {{ background-color: {BG}; color: {TEXT}; }}
        QLineEdit {{
            background-color: {SURFACE};
            color: {TEXT};
            border: 1px solid {LINE};
            border-radius: 8px;
            padding: 10px 13px;
            font-size: 16px;
        }}
        QLineEdit:focus {{ border-color: {ACCENT}; }}
        QPushButton, QToolButton {{
            background-color: {SURFACE_2};
            color: {TEXT};
            border: 1px solid {LINE};
            border-radius: 7px;
            padding: 9px 13px;
            font-weight: 700;
            font-size: 15px;
        }}
        QPushButton:hover, QToolButton:hover {{ border-color: {ACCENT}; background-color: {SURFACE_3}; }}
        QPushButton:checked, QToolButton:checked {{ background-color: {ACCENT}; color: #071311; border-color: {ACCENT}; }}
        QScrollArea {{ border: none; background-color: transparent; }}
        QScrollBar:vertical {{
            width: 10px;
            background: transparent;
            margin: 4px 2px 4px 2px;
        }}
        QScrollBar::handle:vertical {{
            background: #3d4653;
            border-radius: 5px;
            min-height: 42px;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
        QCheckBox {{ color: {TEXT}; spacing: 8px; font-weight: 700; font-size: 15px; }}
        QSlider::groove:horizontal {{ height: 4px; background: {LINE}; border-radius: 2px; }}
        QSlider::handle:horizontal {{ width: 14px; margin: -5px 0; border-radius: 7px; background: {ACCENT}; }}
        QToolTip {{
            background-color: #111318;
            color: {TEXT};
            border: 1px solid {ACCENT};
            border-radius: 6px;
            padding: 8px;
            font-size: 14px;
        }}
        """

    def _make_grid_page(self):
        page = QWidget()
        root = QVBoxLayout(page)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(12)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        self.title_label = QLabel(self._t("title"))
        self.title_label.setStyleSheet(f"font-size: 27px; font-weight: 900; color: {TEXT}; background: transparent;")
        self.subtitle_label = QLabel(self._t("subtitle"))
        self.subtitle_label.setStyleSheet(f"font-size: 14px; color: {MUTED}; background: transparent;")
        title_box.addWidget(self.title_label)
        title_box.addWidget(self.subtitle_label)
        header.addLayout(title_box)
        header.addStretch()

        self.grid_lang_buttons = self._language_buttons()
        header.addLayout(self.grid_lang_buttons)

        self.search = QLineEdit()
        self.search.setPlaceholderText(self._t("search"))
        self.search.setFixedWidth(360)
        self.search.textChanged.connect(self._schedule_filter)
        header.addWidget(self.search)
        root.addLayout(header)

        filters = QHBoxLayout()
        filters.setSpacing(8)
        self.role_buttons = {}
        for role in ROLE_ORDER:
            label = self.data.roles.get(role, {}).get(self.lang) or self.data.roles.get(role, {}).get(DEFAULT_LANG, role)
            btn = self._chip(label, ROLE_COLORS.get(role, ROLE_COLORS[""]))
            btn.clicked.connect(lambda checked, r=role: self._toggle_role(r, checked))
            self.role_buttons[role] = btn
            filters.addWidget(btn)
        filters.addSpacing(12)
        self.franchise_buttons = {}
        for fran, label in FRANCHISES:
            btn = self._chip(FRANCHISE_LABELS[self.lang].get(fran, label), FRANCHISE_COLORS.get(fran, ROLE_COLORS[""]))
            btn.clicked.connect(lambda checked, f=fran: self._toggle_franchise(f, checked))
            self.franchise_buttons[fran] = btn
            filters.addWidget(btn)
        filters.addStretch()
        root.addLayout(filters)

        tier_row = QHBoxLayout()
        self.tier_label = QLabel(self._t("popular_sort"))
        self.tier_label.setStyleSheet(f"color: {MUTED}; font-size: 15px; font-weight: 700; background: transparent;")
        tier_row.addWidget(self.tier_label)
        self.tier_buttons = {}
        for mode, label_key in TIER_MODES:
            btn = self._chip(self._t(label_key))
            btn.clicked.connect(lambda checked, m=mode: self._set_tier_mode(m, checked))
            self.tier_buttons[mode] = btn
            tier_row.addWidget(btn)
        self.reset_btn = QPushButton(self._t("clear"))
        reset = self.reset_btn
        reset.clicked.connect(self._reset_filters)
        tier_row.addWidget(reset)
        tier_row.addStretch()
        self.count_label = QLabel("")
        self.count_label.setStyleSheet(f"color: {MUTED}; background: transparent;")
        tier_row.addWidget(self.count_label)
        root.addLayout(tier_row)

        self.grid_scroll = QScrollArea()
        self.grid_scroll.setWidgetResizable(True)
        self.grid_host = QWidget()
        self.grid_host.setStyleSheet("background: transparent;")
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(2, 2, 2, 18)
        self.grid.setHorizontalSpacing(12)
        self.grid.setVerticalSpacing(12)
        self.grid_scroll.setWidget(self.grid_host)
        root.addWidget(self.grid_scroll, stretch=1)

        self.filter_timer = QTimer(self)
        self.filter_timer.setSingleShot(True)
        self.filter_timer.setInterval(70)
        self.filter_timer.timeout.connect(self._apply_filters)
        return page

    def _make_detail_page(self):
        page = QWidget()
        root = QVBoxLayout(page)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(12)

        top = QHBoxLayout()
        self.back_btn = QPushButton(self._t("back"))
        self.back_btn.clicked.connect(self._show_grid)
        top.addWidget(self.back_btn)
        top.addStretch()
        self.detail_lang_buttons = self._language_buttons()
        top.addLayout(self.detail_lang_buttons)

        self.compact_chk = QCheckBox(self._t("compact_overlay"))
        self.compact_chk.setChecked(self.overlay_compact)
        self.compact_chk.stateChanged.connect(lambda v: self._set_overlay_pref("compact", bool(v)))
        top.addWidget(self.compact_chk)

        self.opacity_label = self._small_label(self._t("opacity"))
        top.addWidget(self.opacity_label)
        self.alpha_slider = QSlider(Qt.Orientation.Horizontal)
        self.alpha_slider.setRange(35, 100)
        self.alpha_slider.setValue(self.overlay_alpha)
        self.alpha_slider.setFixedWidth(110)
        self.alpha_slider.valueChanged.connect(lambda v: self._set_overlay_pref("alpha", v))
        top.addWidget(self.alpha_slider)

        self.scale_label = self._small_label(self._t("scale"))
        top.addWidget(self.scale_label)
        self.scale_slider = QSlider(Qt.Orientation.Horizontal)
        self.scale_slider.setRange(70, 150)
        self.scale_slider.setValue(self.overlay_scale)
        self.scale_slider.setFixedWidth(110)
        self.scale_slider.valueChanged.connect(lambda v: self._set_overlay_pref("scale", v))
        top.addWidget(self.scale_slider)

        self.bg_chk = QCheckBox(self._t("background"))
        self.bg_chk.setChecked(self.overlay_bg)
        self.bg_chk.stateChanged.connect(lambda v: self._set_overlay_pref("bg", bool(v)))
        top.addWidget(self.bg_chk)
        self.border_chk = QCheckBox(self._t("border"))
        self.border_chk.setChecked(self.overlay_border)
        self.border_chk.stateChanged.connect(lambda v: self._set_overlay_pref("border", bool(v)))
        top.addWidget(self.border_chk)
        root.addLayout(top)

        self.detail_body = QHBoxLayout()
        self.detail_body.setSpacing(14)
        root.addLayout(self.detail_body, stretch=1)
        return page

    def _chip(self, text, color=None):
        if color:
            return ColorChipButton(text, color)
        btn = QPushButton(text)
        btn.setCheckable(True)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedHeight(38)
        return btn

    def _chip_style(self, color):
        return f"""
        QPushButton {{
            background-color: {color};
            color: white;
            border: 1px solid rgba(255,255,255,0.26);
            border-radius: 7px;
            padding: 8px 12px;
            font-weight: 900;
        }}
        QPushButton:hover {{
            border: 2px solid {TEXT};
        }}
        QPushButton:checked {{
            background-color: {color};
            color: white;
            border: 3px solid {GOLD};
            padding: 6px 10px;
        }}
        """

    def _language_buttons(self):
        row = QHBoxLayout()
        row.setSpacing(4)
        for lang, label in LANG_OPTIONS:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setFixedHeight(34)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setChecked(lang == self.lang)
            btn.clicked.connect(lambda checked, code=lang: self._set_language(code))
            row.addWidget(btn)
        return row

    def _sync_language_buttons(self):
        for row in (getattr(self, "grid_lang_buttons", None), getattr(self, "detail_lang_buttons", None)):
            if not row:
                continue
            for i in range(row.count()):
                widget = row.itemAt(i).widget()
                if widget:
                    code = LANG_OPTIONS[i][0]
                    widget.blockSignals(True)
                    widget.setChecked(code == self.lang)
                    widget.blockSignals(False)

    def _set_language(self, lang):
        if lang == self.lang:
            self._sync_language_buttons()
            return
        was_detail = self.stack.currentWidget() == self.detail_page
        current_key = self.current_hero.key if self.current_hero else None
        self.lang = lang
        QApplication.setFont(QFont(FONT_FAMILIES.get(self.lang, "Microsoft JhengHei UI"), 12))
        self.setStyleSheet(self._style_sheet())
        self.tiles.clear()
        if self.current_overlay:
            self.current_overlay.close()
            self.current_overlay = None
            self.current_overlay_build = None
            self.selected_build_card = None
        self._refresh_texts()
        if was_detail and current_key:
            self._show_detail(current_key)
        else:
            self.current_hero = None
            self._schedule_filter()

    def _refresh_texts(self):
        self.setWindowTitle(self._t("title"))
        self.title_label.setText(self._t("title"))
        self.subtitle_label.setText(self._t("subtitle"))
        self.search.setPlaceholderText(self._t("search"))
        for role, btn in self.role_buttons.items():
            btn.setText(self.data.roles.get(role, {}).get(self.lang) or self.data.roles.get(role, {}).get(DEFAULT_LANG, role))
            btn.setFont(QFont(FONT_FAMILIES.get(self.lang, "Microsoft JhengHei UI"), 12, QFont.Weight.Bold))
        for fran, btn in self.franchise_buttons.items():
            btn.setText(FRANCHISE_LABELS[self.lang].get(fran, fran))
            btn.setFont(QFont(FONT_FAMILIES.get(self.lang, "Microsoft JhengHei UI"), 12, QFont.Weight.Bold))
        for mode, label_key in TIER_MODES:
            self.tier_buttons[mode].setText(self._t(label_key))
        self.tier_label.setText(self._t("popular_sort"))
        self.reset_btn.setText(self._t("clear"))
        self.back_btn.setText(self._t("back"))
        self.compact_chk.setText(self._t("compact_overlay"))
        self.opacity_label.setText(self._t("opacity"))
        self.scale_label.setText(self._t("scale"))
        self.bg_chk.setText(self._t("background"))
        self.border_chk.setText(self._t("border"))
        self._sync_language_buttons()

    def _small_label(self, text):
        label = QLabel(text)
        label.setStyleSheet(f"color: {MUTED}; font-weight: 700; background: transparent;")
        return label

    def _toggle_role(self, role, checked):
        if checked:
            self.active_roles.add(role)
        else:
            self.active_roles.discard(role)
        self._schedule_filter()

    def _toggle_franchise(self, franchise, checked):
        if checked:
            self.active_franchises.add(franchise)
        else:
            self.active_franchises.discard(franchise)
        self._schedule_filter()

    def _set_tier_mode(self, mode, checked):
        for key, btn in self.tier_buttons.items():
            if key != mode:
                btn.blockSignals(True)
                btn.setChecked(False)
                btn.blockSignals(False)
        self.tier_mode = mode if checked else ""
        self._schedule_filter()

    def _reset_filters(self):
        self.search.clear()
        self.active_roles.clear()
        self.active_franchises.clear()
        self.tier_mode = ""
        for group in (self.role_buttons, self.franchise_buttons, self.tier_buttons):
            for btn in group.values():
                btn.blockSignals(True)
                btn.setChecked(False)
                btn.blockSignals(False)
        self._schedule_filter()

    def _schedule_filter(self):
        if hasattr(self, "filter_timer"):
            self.filter_timer.start()

    def _apply_filters(self):
        query = normalize_query(self.search.text())
        heroes = []
        all_heroes = self.data.heroes_for(self.lang)
        for hero in all_heroes:
            if query and query not in hero.search:
                continue
            if self.active_roles and hero.role not in self.active_roles:
                continue
            if self.active_franchises and hero.franchise not in self.active_franchises:
                continue
            heroes.append(hero)

        if self.tier_mode:
            heroes.sort(key=lambda h: (TIER_ORDER.get(h.tiers.get(self.tier_mode, ""), 99), h.name))
        else:
            heroes.sort(key=lambda h: h.name)

        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget():
                item.widget().hide()
        for extra in self.grid_extras:
            extra.deleteLater()
        self.grid_extras.clear()

        columns = max(1, min(8, (self.grid_scroll.viewport().width() - 8) // (TILE_W + 12)))
        for col in range(9):
            self.grid.setColumnStretch(col, 0)

        if self.tier_mode:
            row_index = 0
            grouped = {}
            for hero in heroes:
                tier = hero.tiers.get(self.tier_mode) or "Unranked"
                grouped.setdefault(tier, []).append(hero)
            for tier in sorted(grouped, key=lambda t: TIER_ORDER.get(t, 99)):
                group = grouped[tier]
                header = self._tier_header(tier, len(group))
                self.grid.addWidget(header, row_index, 0, 1, columns)
                self.grid_extras.append(header)
                row_index += 1
                for index, hero in enumerate(group):
                    tile = self._tile(hero)
                    tile.set_tier(tier if tier != "Unranked" else "")
                    row, col = divmod(index, columns)
                    self.grid.addWidget(tile, row_index + row, col)
                    tile.show()
                row_index += (len(group) - 1) // columns + 1
        else:
            for index, hero in enumerate(heroes):
                tile = self._tile(hero)
                tile.set_tier("")
                row, col = divmod(index, columns)
                self.grid.addWidget(tile, row, col)
                tile.show()
        self.grid.setColumnStretch(columns, 1)
        self.count_label.setText(self._t("heroes_count", shown=len(heroes), total=len(all_heroes)))

    def _tile(self, hero):
        tile = self.tiles.get(hero.key)
        if tile is None:
            tile = HeroTile(hero, self.images)
            tile.clicked.connect(self._show_detail)
            self.tiles[hero.key] = tile
        else:
            tile.set_hero(hero)
        return tile

    def _tier_header(self, tier, count):
        color = TIER_COLORS.get(tier, TIER_COLORS[""])
        header = QWidget()
        header.setFixedHeight(42)
        header.setObjectName("TierHeader")
        header.setStyleSheet(
            f"""
            #TierHeader {{
                background-color: rgba({QColor(color).red()}, {QColor(color).green()}, {QColor(color).blue()}, 34);
                border-left: 6px solid {color};
                border-radius: 8px;
            }}
            """
        )
        row = QHBoxLayout(header)
        row.setContentsMargins(12, 4, 12, 4)
        badge = QLabel(tier if tier != "Unranked" else self._t("unranked"))
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedWidth(76)
        badge.setStyleSheet(
            f"background-color: {color}; color: #101114; border-radius: 6px; "
            "font-size: 17px; font-weight: 900;"
        )
        row.addWidget(badge)
        label = QLabel(self._t("tier_count", count=count))
        label.setStyleSheet(f"color: {TEXT}; font-size: 15px; font-weight: 800; background: transparent;")
        row.addWidget(label)
        row.addStretch()
        return header

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.stack.currentWidget() == self.grid_page:
            self._schedule_filter()

    def _show_grid(self):
        if self.current_overlay:
            self.current_overlay.raise_()
        self.current_hero = None
        self.stack.setCurrentWidget(self.grid_page)
        self._schedule_filter()

    def _show_detail(self, key):
        hero = next((h for h in self.data.heroes_for(self.lang) if h.key == key), None)
        if not hero:
            return
        self.current_hero = hero
        self._rebuild_detail(hero)
        self.stack.setCurrentWidget(self.detail_page)

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            child = item.widget()
            if child:
                child.deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

    def _rebuild_detail(self, hero):
        self._clear_layout(self.detail_body)
        self.selected_build_card = None
        guide = self.data.guide_for(hero, self.lang)
        hero_data = self.data.hero_data(hero.key)

        left = QWidget()
        left.setFixedWidth(340)
        left.setObjectName("DetailLeft")
        left.setStyleSheet(
            f"#DetailLeft {{ background-color: {SURFACE}; border: 1px solid {LINE}; border-radius: 8px; }}"
        )
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(14, 14, 14, 14)
        left_layout.setSpacing(10)

        hero_header = QWidget()
        hero_header.setObjectName("HeroHeader")
        hero_header.setMinimumHeight(132)
        hero_header.setStyleSheet(
            f"#HeroHeader {{ background-color: {SURFACE_2}; border: 1px solid {LINE}; border-radius: 8px; }}"
        )
        hero_header_layout = QHBoxLayout(hero_header)
        hero_header_layout.setContentsMargins(12, 12, 12, 12)
        hero_header_layout.setSpacing(12)

        portrait_frame = QWidget()
        portrait_frame.setFixedSize(112, 112)
        portrait_frame.setStyleSheet("background: transparent;")
        portrait_layout = QVBoxLayout(portrait_frame)
        portrait_layout.setContentsMargins(0, 0, 0, 0)
        portrait = QLabel()
        portrait.setFixedSize(108, 108)
        portrait.setPixmap(self.images.portrait_fit(hero.key, 108))
        portrait.setAlignment(Qt.AlignmentFlag.AlignCenter)
        portrait_layout.addWidget(portrait, alignment=Qt.AlignmentFlag.AlignCenter)
        hero_header_layout.addWidget(portrait_frame)

        info_layout = QVBoxLayout()
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(7)

        name = QLabel(hero.name)
        name.setWordWrap(True)
        name.setStyleSheet(f"font-size: 23px; font-weight: 900; color: {TEXT}; background: transparent;")
        info_layout.addWidget(name)
        en = QLabel(hero.name_en)
        en.setStyleSheet(f"font-size: 15px; color: {MUTED}; background: transparent;")
        info_layout.addWidget(en)

        role = QLabel(hero.role_label)
        role.setAlignment(Qt.AlignmentFlag.AlignCenter)
        role.setFixedHeight(32)
        role.setStyleSheet(
            f"background-color: {ROLE_COLORS.get(hero.role, ROLE_COLORS[''])}; color: white; "
            "font-size: 15px; font-weight: 800; border-radius: 6px; padding: 7px;"
        )
        info_layout.addWidget(role)

        url = guide.get("url", "")
        if url:
            open_btn = QPushButton(self._t("open_guide"))
            open_btn.setFixedHeight(34)
            open_btn.clicked.connect(lambda: webbrowser.open(url))
            info_layout.addWidget(open_btn)
        info_layout.addStretch()
        hero_header_layout.addLayout(info_layout, stretch=1)
        left_layout.addWidget(hero_header)

        pc = guide.get("pros_and_cons", {})
        if pc.get("strengths"):
            self._section(left_layout, self._t("strengths"), GREEN)
            for item in pc.get("strengths", [])[:6]:
                left_layout.addWidget(self._bullet(item, GREEN))
        if pc.get("weaknesses"):
            self._section(left_layout, self._t("weaknesses"), RED)
            for item in pc.get("weaknesses", [])[:6]:
                left_layout.addWidget(self._bullet(item, RED))
        left_layout.addStretch()

        right_scroll = QScrollArea()
        right_scroll.setWidgetResizable(True)
        right_host = QWidget()
        right_host.setStyleSheet("background: transparent;")
        right = QVBoxLayout(right_host)
        right.setContentsMargins(0, 0, 0, 20)
        right.setSpacing(12)

        tips = guide.get("explanations", {}).get("tips_and_tricks", [])
        if tips:
            tips_box = QWidget()
            tips_box.setObjectName("TipsBox")
            tips_box.setStyleSheet(
                f"#TipsBox {{ background-color: {SURFACE}; border: 1px solid {LINE}; border-radius: 8px; }}"
            )
            tips_layout = QVBoxLayout(tips_box)
            tips_layout.setContentsMargins(14, 12, 14, 12)
            self._section(tips_layout, self._t("tips"), ACCENT)
            for item in tips[:5]:
                tips_layout.addWidget(self._bullet(item, ACCENT))
            right.addWidget(tips_box)

        self._section(right, self._t("builds"), GOLD)
        lookup = self._talent_lookup(hero_data)
        builds = guide.get("builds", [])
        if not builds:
            empty = QLabel(self._t("empty_builds"))
            empty.setStyleSheet(f"color: {MUTED}; background: transparent;")
            right.addWidget(empty)
        for index, build in enumerate(builds, start=1):
            card = self._build_card(build, lookup, index)
            card.clicked.connect(lambda b, lu=lookup, c=card: self._toggle_overlay(b, lu, c))
            right.addWidget(card)
        right.addStretch()
        right_scroll.setWidget(right_host)

        self.detail_body.addWidget(left)
        self.detail_body.addWidget(right_scroll, stretch=1)

    def _section(self, layout, title, color=ACCENT):
        label = QLabel(title)
        label.setStyleSheet(f"color: {color}; font-size: 15px; font-weight: 900; background: transparent;")
        layout.addWidget(label)

    def _bullet(self, text, color):
        label = QLabel(f"<span style='color:{color}; font-weight:900;'>|</span> {rich_text(text, self.data.hero_colors)}")
        label.setTextFormat(Qt.TextFormat.RichText)
        label.setWordWrap(True)
        label.setStyleSheet(f"color: {TEXT}; font-size: 15px; background: transparent;")
        return label

    def _talent_lookup(self, hero_data):
        lookup = {}

        def add(value, talent):
            key = normalize_query(value)
            if key:
                lookup[key] = talent

        for talents in hero_data.get("talents", {}).values():
            for talent in talents:
                add(talent.get("nameId"), talent)
                add(talent.get("buttonId"), talent)
                for value in talent.get("name", {}).values():
                    add(value, talent)
        return lookup

    def _find_talent(self, text, lookup):
        raw = clean_text(text)
        match = re.search(r"\(([^)]+)\)", raw)
        query = normalize_query(match.group(1) if match else raw)
        if query in lookup:
            return lookup[query]
        for key, talent in lookup.items():
            if query and (query in key or key in query):
                return talent
        return None

    def _build_card(self, build, lookup, index=1):
        card = BuildCard(build)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 12, 14, 12)
        layout.setSpacing(10)

        top = QHBoxLayout()
        build_name = clean_text(build.get("name", "")) or self._t("build_number", index=index)
        name = QLabel(build_name or self._t("build_number", index=index))
        name.setStyleSheet(f"color: {GOLD}; font-size: 19px; font-weight: 900; background: transparent;")
        top.addWidget(name)
        top.addStretch()
        hint = QLabel(self._t("show_overlay"))
        hint.setStyleSheet(f"color: {MUTED}; font-size: 14px; background: transparent;")
        top.addWidget(hint)
        layout.addLayout(top)

        desc = clean_text(build.get("description", ""))
        if desc:
            desc_label = QLabel(rich_text(desc[:360], self.data.hero_colors) + ("..." if len(desc) > 360 else ""))
            desc_label.setTextFormat(Qt.TextFormat.RichText)
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet(f"color: {MUTED}; font-size: 15px; background: transparent;")
            layout.addWidget(desc_label)

        for tier in build.get("talents", []):
            row = QHBoxLayout()
            row.setSpacing(8)
            lvl = QLabel(self._level_label(tier.get("level", "")))
            lvl.setFixedWidth(72 if self.lang == "en" else 64)
            lvl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lvl.setStyleSheet(
                f"background-color: {SURFACE_3}; color: {TEXT}; border-radius: 5px; "
                "font-size: 14px; font-weight: 900; padding: 5px;"
            )
            row.addWidget(lvl)

            rec = tier.get("recommended", "")
            row.addWidget(self._talent_badge(rec, lookup, primary=True))
            for item in tier.get("situational", [])[:4]:
                row.addWidget(self._talent_badge(item, lookup, primary=False))
            row.addStretch()
            layout.addLayout(row)
        return card

    def _talent_badge(self, text, lookup, primary):
        talent = self._find_talent(text, lookup)
        wrap = QWidget()
        wrap.setStyleSheet("background: transparent;")
        row = QHBoxLayout(wrap)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        if talent:
            icon = TooltipLabel()
            icon.setPixmap(self.images.icon(talent.get("icon"), 32))
            icon.setFixedSize(32, 32)
            icon.setToolTip(self._talent_tooltip(talent, text))
            row.addWidget(icon)
            name = talent.get("name", {}).get(self.lang) or talent.get("name", {}).get(DEFAULT_LANG, clean_text(text))
            label_text = clean_text(name)
        else:
            label_text = clean_text(text)
        label = TooltipLabel(label_text)
        if talent:
            label.setToolTip(self._talent_tooltip(talent, text))
        label.setStyleSheet(
            f"color: {GOLD if primary else MUTED}; font-size: 15px; font-weight: {'900' if primary else '700'}; "
            "background: transparent;"
        )
        label.setFixedHeight(32)
        row.addWidget(label)
        return wrap

    def _talent_tooltip(self, talent, fallback):
        name = talent.get("name", {}).get(self.lang) or talent.get("name", {}).get(DEFAULT_LANG, clean_text(fallback))
        desc = (
            talent.get("fullDesc", {}).get(self.lang)
            or talent.get("shortDesc", {}).get(self.lang)
            or talent.get("fullDesc", {}).get(DEFAULT_LANG)
            or talent.get("shortDesc", {}).get(DEFAULT_LANG, "")
        )
        return f"<b>{html.escape(clean_text(name))}</b><br>{rich_text(desc)}"

    def _level_label(self, value):
        match = re.search(r"\d+", clean_text(value))
        num = match.group(0) if match else clean_text(value)
        if self.lang == "en":
            return f"Level {num}"
        if self.lang == "zh-cn":
            return f"等级 {num}"
        return f"等級 {num}"

    def _set_overlay_pref(self, key, value):
        if key == "compact":
            self.overlay_compact = bool(value)
        elif key == "alpha":
            self.overlay_alpha = int(value)
        elif key == "scale":
            self.overlay_scale = int(value)
        elif key == "bg":
            self.overlay_bg = bool(value)
        elif key == "border":
            self.overlay_border = bool(value)
        if self.current_overlay_build:
            build, lookup = self.current_overlay_build
            geom = self.current_overlay.geometry() if self.current_overlay else None
            self._show_overlay(build, lookup, geom)

    def _toggle_overlay(self, build, lookup, card=None):
        if self.current_overlay and self.current_overlay_build and self.current_overlay_build[0] is build:
            self.current_overlay.close()
            self.current_overlay = None
            self.current_overlay_build = None
            self._select_build_card(None)
            return
        geom = self.current_overlay.geometry() if self.current_overlay else None
        self._select_build_card(card)
        self._show_overlay(build, lookup, geom)

    def _select_build_card(self, card):
        if self.selected_build_card and self.selected_build_card is not card:
            self.selected_build_card.set_selected(False)
        self.selected_build_card = card
        if self.selected_build_card:
            self.selected_build_card.set_selected(True)

    def _show_overlay(self, build, lookup, geom=None):
        if self.current_overlay:
            self.current_overlay.close()
        overlay = FloatingBuild(self.overlay_alpha, self.overlay_bg, self.overlay_border)
        self.current_overlay = overlay
        self.current_overlay_build = (build, lookup)

        scale = self.overlay_scale / 100.0
        if self.overlay_compact:
            margin_x = max(7, int(9 * scale))
            margin_y = max(6, int(7 * scale))
            overlay.layout.setContentsMargins(margin_x, margin_y, margin_x, margin_y)
            overlay.layout.setSpacing(max(3, int(4 * scale)))
        else:
            overlay.layout.setContentsMargins(12, 10, 12, 10)
            overlay.layout.setSpacing(max(5, int(6 * scale)))

        for tier in build.get("talents", []):
            row_widget = QWidget()
            row_widget.setStyleSheet("background: transparent;")
            row_widget.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            row = QHBoxLayout(row_widget)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(max(4, int(6 * scale)))

            lvl_raw = self._level_label(tier.get("level", ""))
            lvl_match = re.search(r"\d+", lvl_raw)
            lvl = QLabel(lvl_match.group(0) if self.overlay_compact and lvl_match else lvl_raw)
            lvl.setFixedWidth(max(24, int((26 if self.overlay_compact else 78) * scale)))
            lvl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            lvl.setStyleSheet(f"color: {GOLD}; font-weight: 900; font-size: {max(12, int(15 * scale))}px; background: transparent;")
            row.addWidget(lvl)

            self._overlay_talent(row, tier.get("recommended", ""), lookup, scale, True)
            if not self.overlay_compact:
                for item in tier.get("situational", [])[:3]:
                    self._overlay_talent(row, item, lookup, scale, False)
                row.addStretch()
            overlay.layout.addWidget(row_widget)

        overlay.adjustSize()
        if self.overlay_compact:
            compact_width = max(96, int(96 * scale + 20))
            overlay.setFixedWidth(compact_width)
            overlay.container.setFixedWidth(compact_width)
            overlay.adjustSize()
        if geom:
            overlay.move(geom.topLeft())
        else:
            overlay.move(self.x() + 36, self.y() + 90)
        overlay.show()

    def _overlay_talent(self, row, text, lookup, scale, primary):
        talent = self._find_talent(text, lookup)
        size = max(24, int(32 * scale))
        if talent:
            icon = TooltipLabel()
            icon.setPixmap(self.images.icon(talent.get("icon"), size))
            icon.setFixedSize(size, size)
            icon.setToolTip(self._talent_tooltip(talent, text))
            row.addWidget(icon)
        else:
            label = TooltipLabel(clean_text(text))
            label.setStyleSheet(
                f"color: {GOLD if primary else MUTED}; font-weight: 900; "
                f"font-size: {max(12, int(14 * scale))}px; background: transparent;"
            )
            row.addWidget(label)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    QToolTip.setFont(QFont("Microsoft JhengHei UI", 11))
    window = HotsModern()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
