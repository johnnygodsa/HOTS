import sys
import os
import json
import re
import math
import webbrowser
import ctypes
from PIL import Image, ImageDraw

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QScrollArea, QFrame,
    QSizePolicy, QSlider, QCheckBox, QStackedWidget, QGridLayout, QTextBrowser,
    QGraphicsOpacityEffect, QLayout, QToolTip
)
from PyQt6.QtGui import (
    QPixmap, QImage, QColor, QFont, QFontDatabase, QPainter,
    QPainterPath, QBrush, QCursor, QMouseEvent, QTextDocument, QPen
)
from PyQt6.QtCore import Qt, QPoint, QSize, pyqtSignal, QEvent, QTimer, QRectF

CONFIG_DIR = os.path.join(os.environ.get('APPDATA', ''), 'HotsOverlay')
CONFIG_FILE = os.path.join(CONFIG_DIR, 'settings.json')

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    return {"overlay_hotkey": "ctrl+alt+o"}

def save_config(config):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f)
    except:
        pass

def clean_text(text):
    if not text: return ""
    text = text.strip()
    text = re.sub(r' +', ' ', text)
    text = re.sub(r'(?<=[\u4e00-\u9fff，。！？、：；（）《》])\s+|\s+(?=[\u4e00-\u9fff，。！？、：；（）《》])', '', text)
    return text

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

font_path = os.path.join(BASE_DIR, 'NotoSansTC-VF.ttf')

PORTRAIT_DIR = os.path.join(BASE_DIR, "heroes-images-master", "heroportraits")
TALENT_JSON  = os.path.join(BASE_DIR, "hots_trilingual_talents.json")
DATA_JSON    = os.path.join(BASE_DIR, "hots_heroes_data_zh-tw.json")

LANG = "zh-tw"

_PORTRAIT_ALT = {
    'Amazon':      'd2amazonf',    'L90ETC':      'l90etc',
    'LostVikings': 'lostvikings',  'SgtHammer':   'sgthammer',
    'Greymane':    'genngreymane', 'NexusHunter': 'nexus2',
    'Tinker':      'gazlowe',      'Crusader':    'johanna',
    'Dryad':       'lunara',
}

def portrait_path(key):
    stem = _PORTRAIT_ALT.get(key, key.lower())
    p = os.path.join(PORTRAIT_DIR, f"ui_targetportrait_hero_{stem}.png")
    return p if os.path.exists(p) else None

KEY_TO_GUIDE = {
    'KelThuzad':   'Kel Thuzad',    'LiLi':        'Li Li',
    'LostVikings': 'The Lost Vikings','SgtHammer':  'Sgt Hammer',
    'L90ETC':      'E T C',         'MalGanis':    'Malganis',
    'DVa':         'Dva',           'Amazon':      'Cassia',
    'Barbarian':   'Sonya',         'Butcher':     'The Butcher',
    'Crusader':    'Johanna',       'DemonHunter': 'Valla',
    'Dryad':       'Lunara',        'FaerieDragon':'Brightwing',
    'Firebat':     'Blaze',         'Medic':       'Lt Morales',
    'Monk':        'Kharazim',      'Necromancer': 'Xul',
    'NexusHunter': 'Qhira',         'Tinker':      'Gazlowe',
    'WitchDoctor': 'Nazeebo',       'Wizard':      'Li Ming',
    'MeiOW':       'Mei',
}

ROLE_COLORS = {
    'TANK':            '#2e5fa3', 'E.T.C.':          '#26528f',
    'SUPPORT':         '#5b3d8f', 'RANGED ASSASSIN':  '#9e2b2b',
    'MELEE ASSASSIN':  '#b84614', 'HEALER':           '#2a7a52',
    'BRUISER':         '#c77826', '':                 '#3a3a5c',
}

BG       = '#0c0c1a'
PANEL_BG = '#12122a'
CARD_BG  = '#1a1a30'
TEXT     = '#e0e0ff'
SUBTEXT  = '#8888bb'
ACCENT   = '#5b8cf5'
GOLD     = '#f0c060'
GREEN    = '#6fc88a'
RED      = '#e06060'

HEX_GAP  = 6
PORTRAIT_SIZE = 70
COLS     = 11
WIN_W, WIN_H = 950, 700

_BG_RGB = (12, 12, 26)

def make_circle_portrait(img_path, d=100, border_color='#8899dd', scale=1.5):
    try:
        src = Image.open(img_path).convert("RGBA")
        sw, sh = src.size
        new_w, new_h = int(sw * scale), int(sh * scale)
        src = src.resize((new_w, new_h), Image.LANCZOS)
        
        padded = Image.new("RGBA", (d, d), (0, 0, 0, 0))
        padded.paste(src, ((d-new_w)//2, (d-new_h)//2))
        src = padded
    except Exception:
        src = Image.new("RGBA", (d, d), (60, 60, 100, 255))

    # Removed solid background fill to keep the avatar transparent

    mask = Image.new("L", (d, d), 0)
    mdraw = ImageDraw.Draw(mask)
    margin = 3
    mdraw.ellipse((margin, margin, d-margin, d-margin), fill=255)

    out = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    out.paste(src, mask=mask)

    r, g, b = int(border_color[1:3], 16), int(border_color[3:5], 16), int(border_color[5:7], 16)
    bd = ImageDraw.Draw(out)
    for offset in range(0, 2):
        alpha_val = 255 if offset == 0 else 120
        bd.ellipse((margin - offset, margin - offset, d - margin + offset, d - margin + offset), 
                   outline=(r, g, b, alpha_val))
    return out

def pil_to_pixmap(pil_img):
    data = pil_img.tobytes("raw", "RGBA")
    qim = QImage(data, pil_img.width, pil_img.height, QImage.Format.Format_RGBA8888)
    return QPixmap.fromImage(qim)

class HoverLabel(QLabel):
    def enterEvent(self, event):
        if self.toolTip():
            QToolTip.showText(QCursor.pos(), self.toolTip(), self)
        super().enterEvent(event)

class ClickableLabel(QLabel):
    clicked = pyqtSignal()
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

class FramelessOverlay(QWidget):
    def __init__(self, bg_visible, border_visible, alpha):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.bg_visible = bg_visible
        self.border_visible = border_visible
        self.alpha_val = alpha
        
        self.drag_pos = None

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)
        self.container = QWidget(self)
        self.container.setObjectName("OverlayContainer")
        self.layout.addWidget(self.container)
        
        self.update_style()
        self.setWindowOpacity(self.alpha_val / 100.0)

    def update_style(self):
        bg_col = '#1a1a30' if self.bg_visible else '#000000'
        bw = 2 if self.border_visible else 0
        bg_css = f"background-color: {bg_col};" if self.bg_visible else "background-color: transparent;"
        border_css = f"border: {bw}px solid {GOLD};" if self.border_visible else "border: none;"
        self.container.setStyleSheet(f"#OverlayContainer {{ {bg_css} {border_css} border-radius: 4px; }}")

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

class HotsOverlay(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HOTS 英雄攻略速查")
        self.setFixedSize(WIN_W, WIN_H)
        
        self.setStyleSheet(f"""
            * {{ font-family: 'Noto Sans TC'; }}
            QMainWindow {{ background-color: {BG}; }}
            QScrollArea {{ border: none; background-color: #0c0c1a; }}
            QScrollBar:vertical, QScrollBar:horizontal {{
                width: 0px;
                height: 0px;
                background: transparent;
            }}
            QToolTip {{
                background-color: #1a1a30;
                color: #e0e0ff;
                border: 1px solid #5b8cf5;
                font-family: 'Noto Sans TC';
                font-size: 11pt;
                padding: 4px;
            }}
        """)

        font_id = QFontDatabase.addApplicationFont(font_path)
        if font_id != -1:
            font_family = QFontDatabase.applicationFontFamilies(font_id)[0]
            app_font = QFont(font_family)
            QApplication.setFont(app_font)
        
        self._active_filters = set()
        self._active_tier_mode = None
        self._tier_labels = {}
        self._filter_labels = {}

        self._overlay_simple_mode = False
        self._overlay_alpha = 85
        self._overlay_bg_visible = True
        self._overlay_border_visible = True
        self._overlay_scale = 100

        print("Loading data...")
        with open(TALENT_JSON, encoding='utf-8') as f:
            self.td = json.load(f)
        with open(DATA_JSON, encoding='utf-8') as f:
            self.gd = json.load(f)

        self.heroes = sorted(
            [(k, v) for k, v in self.td.items() if not k.startswith('_')],
            key=lambda x: x[1].get('name', {}).get(LANG, x[0])
        )
        self._hero_colors = {}
        for k, v in self.heroes:
            zh_name = v.get('name', {}).get(LANG, k)
            self._hero_colors[zh_name] = ROLE_COLORS.get(v.get('role', ''), '#ffffff')
            
        self._roles = self.td.get('_roles', {})
        self._ui = self.td.get('_ui', {}).get(LANG, {})
        self._guide_map = {
            k: KEY_TO_GUIDE.get(k, k)
            for k, _ in self.heroes
            if KEY_TO_GUIDE.get(k, k) in self.gd
        }
        for k, _ in self.heroes:
            if k not in self._guide_map and k in self.gd:
                self._guide_map[k] = k

        print(f"  Heroes: {len(self.heroes)}  Guide map: {len(self._guide_map)}")

        print("Pre-loading portraits...")
        self._portrait_small = {}
        self._portrait_large = {}
        self._talent_images = {}
        self._load_portraits()
        print("Pre-loading talent icons...")
        self._preload_talents()
        print("  Done.")

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        self.page_grid = QWidget()
        self.page_grid.setStyleSheet(f"background-color: {BG};")
        self.stacked_widget.addWidget(self.page_grid)
        self._build_grid_page()

        self._detail_pages = {}
        self._current_build_overlay = None
        self._current_bcard = None

    def _load_portraits(self):
        for key, _ in self.heroes:
            p = portrait_path(key)
            try:
                img_s = make_circle_portrait(p, PORTRAIT_SIZE, scale=0.8)
                self._portrait_small[key] = pil_to_pixmap(img_s)
                if p:
                    img_l = make_circle_portrait(p, 120, scale=1.1)
                    self._portrait_large[key] = pil_to_pixmap(img_l)
            except Exception as ex:
                print(f"  Portrait error {key}: {ex}")

    def _preload_talents(self):
        unique_icons = set()
        for h, d in self.td.items():
            if h.startswith('_'): continue
            for lvl, t_list in d.get('talents', {}).items():
                for t in t_list:
                    icon_name = t.get('icon')
                    if icon_name: unique_icons.add(icon_name)
                    
        for icon_name in unique_icons:
            icon_path = os.path.join(BASE_DIR, "heroes-images-master", "abilitytalents", icon_name)
            if os.path.exists(icon_path) and icon_path not in self._talent_images:
                try:
                    pixmap = QPixmap(icon_path).scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    self._talent_images[icon_path] = pixmap
                except Exception:
                    pass

    def center_window(self, w, h):
        self.setFixedSize(w, h)
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - w) // 2
        y = (screen.height() - h) // 2
        self.move(x, y)

    def _show_grid(self):
        self.stacked_widget.setCurrentWidget(self.page_grid)
        self.center_window(950, 700)

    def _show_detail(self, key):
        if key not in self._detail_pages:
            page = self._build_detail_page(key)
            self.stacked_widget.addWidget(page)
            self._detail_pages[key] = page
            
        self.stacked_widget.setCurrentWidget(self._detail_pages[key])
        self.center_window(1240, 840)

    def _build_grid_page(self):
        layout = QVBoxLayout(self.page_grid)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Top Bar
        top_bar = QWidget()
        top_bar.setStyleSheet("background-color: #08081a;")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(16, 8, 16, 8)
        
        title = QLabel("⚡ HOTS 英雄速查")
        title.setStyleSheet(f"color: {ACCENT}; font-size: 16pt; font-weight: bold;")
        top_layout.addWidget(title)
        
        self.search_var = QLineEdit()
        self.search_var.setPlaceholderText("搜尋英雄...")
        self.search_var.setStyleSheet(f"background-color: #1a1a38; color: {TEXT}; border: none; padding: 4px; font-size: 11pt;")
        self.search_var.setFixedWidth(200)
        self.search_var.textChanged.connect(self._filter_grid)
        top_layout.addWidget(self.search_var)
        
        top_layout.addStretch()
        layout.addWidget(top_bar)

        # Filters Bar
        filter_bar = QWidget()
        filter_bar.setStyleSheet(f"background-color: {BG};")
        f_layout = QVBoxLayout(filter_bar)
        f_layout.setContentsMargins(12, 4, 12, 4)
        
        row1 = QHBoxLayout()
        row1.setAlignment(Qt.AlignmentFlag.AlignLeft)
        main_roles = ['TANK', 'BRUISER', 'MELEE ASSASSIN', 'RANGED ASSASSIN', 'HEALER', 'SUPPORT']
        for role_key in main_roles:
            role_data = self._roles.get(role_key, {})
            label_text = role_data.get(LANG, role_key)
            if label_text == "近戰刺客":
                label_text = "近戰"
            elif label_text == "遠程刺客":
                label_text = "遠程"
            elif label_text == "治療者":
                label_text = "治療"
            color = ROLE_COLORS.get(role_key, ROLE_COLORS[''])
            
            lbl = ClickableLabel(f"  {label_text}  ")
            lbl.setStyleSheet(f"background-color: {color}; color: white; font-weight: bold; font-size: 11pt; padding: 2px;")
            lbl.setCursor(Qt.CursorShape.PointingHandCursor)
            lbl.clicked.connect(lambda r=role_key: self._toggle_filter(r))
            self._filter_labels[role_key] = lbl
            row1.addWidget(lbl)
            
        f_layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setAlignment(Qt.AlignmentFlag.AlignLeft)
        
        franchises = [('Warcraft','魔獸世界'), ('StarCraft','星海爭霸'), 
                      ('Diablo','暗黑破壞神'), ('Overwatch','鬥陣特攻'), ('Nexus','暴雪英霸')]
        for fran, zh in franchises:
            lbl = ClickableLabel(f" {zh} ")
            lbl.setStyleSheet(f"background-color: #333344; color: white; font-weight: bold; font-size: 11pt; padding: 2px;")
            lbl.setCursor(Qt.CursorShape.PointingHandCursor)
            lbl.clicked.connect(lambda f=fran: self._toggle_filter(f))
            self._filter_labels[fran] = lbl
            row2.addWidget(lbl)

        sep = QLabel(" | ")
        sep.setStyleSheet("color: #555; font-size: 11pt;")
        row2.addWidget(sep)

        tier_modes = [('general', '綜合排名'), ('master', '排名對戰'), ('aram', '單中排名'), ('quick_match', '快速對戰')]
        for mode, zh in tier_modes:
            lbl = ClickableLabel(f" {zh} ")
            lbl.setStyleSheet(f"background-color: #333344; color: white; font-weight: bold; font-size: 10pt; padding: 2px;")
            lbl.setCursor(Qt.CursorShape.PointingHandCursor)
            lbl.clicked.connect(lambda m=mode: self._toggle_tier_mode(m))
            self._tier_labels[mode] = lbl
            row2.addWidget(lbl)

        f_layout.addLayout(row2)
        layout.addWidget(filter_bar)

        # Scroll Area for Grid
        self.grid_scroll = QScrollArea()
        self.grid_scroll.setWidgetResizable(True)
        
        self.grid_container = QWidget()
        self.grid_container.setStyleSheet(f"background-color: {BG};")
        self.grid_scroll.setWidget(self.grid_container)
        layout.addWidget(self.grid_scroll)
        
        self._all_heroes = list(self.heroes)
        self._hero_widgets = []
        
        QTimer.singleShot(50, lambda: self._draw_grid(self._all_heroes))

    def _toggle_filter(self, f_name):
        if f_name in self._active_filters:
            self._active_filters.remove(f_name)
        else:
            self._active_filters.add(f_name)
            
        for k, lbl in self._filter_labels.items():
            color = ROLE_COLORS.get(k, '#333344')
            if k in self._active_filters:
                lbl.setStyleSheet(f"background-color: {color}; color: white; font-weight: bold; font-size: 11pt; padding: 2px; border: 2px solid {GOLD};")
            else:
                lbl.setStyleSheet(f"background-color: {color}; color: white; font-weight: bold; font-size: 11pt; padding: 2px; border: none;")
        self._filter_grid()

    def _toggle_tier_mode(self, mode):
        for m, lbl in self._tier_labels.items():
            lbl.setStyleSheet(f"background-color: #333344; color: white; font-weight: bold; font-size: 10pt; padding: 2px;")
            
        if self._active_tier_mode == mode:
            self._active_tier_mode = None
        else:
            self._active_tier_mode = mode
            self._tier_labels[mode].setStyleSheet(f"background-color: {ACCENT}; color: white; font-weight: bold; font-size: 10pt; padding: 2px;")
            
        self._filter_grid()

    def _filter_grid(self):
        q = self.search_var.text().strip().lower()
        if not q:
            filtered = self._all_heroes.copy()
        else:
            filtered = [(k, d) for k, d in self._all_heroes
                        if q in d.get('name', {}).get(LANG, '').lower()
                        or q in d.get('name', {}).get('en', '').lower()
                        or q in k.lower()]
                        
        if self._active_tier_mode:
            tier_order = {'S': 0, 'A': 1, 'B': 2, 'C': 3, 'D': 4}
            filtered.sort(key=lambda x: tier_order.get(x[1].get('tiers', {}).get(self._active_tier_mode, ''), 99))
            
        self._draw_grid(filtered)

    def _clear_grid(self):
        for w in self._hero_widgets:
            w.setParent(None)
            w.deleteLater()
        self._hero_widgets.clear()

    def _draw_grid(self, heroes):
        self._clear_grid()
        
        dx = PORTRAIT_SIZE + HEX_GAP
        dy = PORTRAIT_SIZE * 0.866 + 30
        
        COLS = int((WIN_W - PORTRAIT_SIZE * 1.5) / dx)
        if COLS < 1: COLS = 1

        grid_width = COLS * dx + PORTRAIT_SIZE * 0.5
        pad_x = (WIN_W - grid_width) // 2
        if pad_x < PORTRAIT_SIZE // 2:
            pad_x = PORTRAIT_SIZE // 2 + 14
        pad_y = PORTRAIT_SIZE // 2 + 14

        layout_data = [] 
        
        if self._active_tier_mode:
            tier_order = {'S': 0, 'A': 1, 'B': 2, 'C': 3, 'D': 4, 'Unranked': 5}
            tier_groups = {}
            for k, d in heroes:
                tier = d.get('tiers', {}).get(self._active_tier_mode)
                if not tier: tier = 'Unranked'
                if tier not in tier_groups: tier_groups[tier] = []
                tier_groups[tier].append((k, d))
                
            sorted_tiers = sorted(tier_groups.keys(), key=lambda t: tier_order.get(t, 99))
            
            current_y = pad_y
            for tier in sorted_tiers:
                t_list = tier_groups[tier]
                if not t_list: continue
                
                if self._active_filters:
                    t_list.sort(key=lambda x: x[1].get('role', '') not in self._active_filters and x[1].get('franchise', '') not in self._active_filters)
                
                rows_needed = (len(t_list) - 1) // COLS + 1
                t_bg_color = {
                    'S':'rgba(255, 100, 100, 70)',
                    'A':'rgba(100, 255, 100, 70)',
                    'B':'rgba(100, 100, 255, 70)',
                    'C':'rgba(255, 255, 100, 70)',
                    'D':'rgba(255, 150, 100, 70)'
                }.get(tier, 'rgba(255, 255, 255, 40)')
                
                accent_color = {
                    'S':'#ff8888', 'A':'#88ff88', 'B':'#8888ff', 'C':'#ffff88', 'D':'#ffbb88'
                }.get(tier, '#ffffff')
                
                y1 = current_y - PORTRAIT_SIZE/2 - 20
                y2 = current_y + (rows_needed - 1) * dy + PORTRAIT_SIZE/2 + 40
                x1 = pad_x - PORTRAIT_SIZE/2 - 20
                x2 = max(WIN_W, pad_x + COLS * dx + 100)
                
                if tier != 'Unranked':
                    bg_lbl = QLabel(self.grid_container)
                    bg_lbl.setStyleSheet(f"""
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t_bg_color}, stop:1 rgba(0,0,0,0));
                        border-left: 4px solid {accent_color};
                    """)
                    bg_lbl.setGeometry(int(x1), int(y1), int(x2-x1), int(y2-y1))
                    bg_lbl.show()
                    self._hero_widgets.append(bg_lbl)
                    
                    t_lbl = QLabel(tier, self.grid_container)
                    t_lbl.setStyleSheet(f"color: {accent_color}; font-size: 64pt; font-weight: 900; background: transparent;")
                    t_lbl.move(int(x1 + 10), int(y1 + (y2-y1)//2 - 50))
                    t_lbl.show()
                    self._hero_widgets.append(t_lbl)

                for i, (k, d) in enumerate(t_list):
                    col = i % COLS
                    row = i // COLS
                    is_masked = False
                    if self._active_filters and d.get('role', '') not in self._active_filters and d.get('franchise', '') not in self._active_filters:
                        is_masked = True
                    layout_data.append((k, d, col, row, is_masked, current_y))
                    
                current_y += rows_needed * dy + 40
        else:
            if self._active_filters:
                heroes.sort(key=lambda x: x[1].get('role', '') not in self._active_filters and x[1].get('franchise', '') not in self._active_filters)
            for i, (k, d) in enumerate(heroes):
                col = i % COLS
                row = i // COLS
                is_masked = False
                if self._active_filters and d.get('role', '') not in self._active_filters and d.get('franchise', '') not in self._active_filters:
                    is_masked = True
                layout_data.append((k, d, col, row, is_masked, pad_y))

        max_y = 0
        for key, data, col, row, is_masked, current_tier_y in layout_data:
            stagger = PORTRAIT_SIZE * 0.5 if (row % 2 and not self._active_tier_mode) else 0
            tier_offset = 60 if self._active_tier_mode else 0
            cx = pad_x + col * dx + stagger + tier_offset
            cy = current_tier_y + row * dy

            role  = data.get('role', '')
            fran  = data.get('franchise', '')
            name  = data.get('name', {}).get(LANG, key)

            container = QWidget(self.grid_container)
            container.setFixedSize(PORTRAIT_SIZE, PORTRAIT_SIZE + 24)
            container.setStyleSheet("background: transparent;")
            container.move(int(cx - PORTRAIT_SIZE/2), int(cy - PORTRAIT_SIZE/2))
            self._hero_widgets.append(container)

            img_lbl = ClickableLabel(container)
            img_lbl.setFixedSize(PORTRAIT_SIZE, PORTRAIT_SIZE)
            img_lbl.setCursor(Qt.CursorShape.PointingHandCursor)
            pixmap = self._portrait_small.get(key)
            if pixmap:
                img_lbl.setPixmap(pixmap)
            img_lbl.clicked.connect(lambda k=key: self._show_detail(k))

            if is_masked:
                op = QGraphicsOpacityEffect()
                op.setOpacity(0.3)
                img_lbl.setGraphicsEffect(op)

            name_lbl = QLabel(name[:6], container)
            name_lbl.setStyleSheet("color: #ddeeff; font-size: 10pt; font-weight: bold;")
            name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            name_lbl.setFixedWidth(PORTRAIT_SIZE)
            name_lbl.move(0, PORTRAIT_SIZE + 2)

            img_lbl.show()
            self._hero_widgets.append(img_lbl)
            
            # Filter Icon logic
            active_roles = [f for f in self._active_filters if f in ROLE_COLORS]
            active_frans = [f for f in self._active_filters if f in ["Warcraft", "StarCraft", "Diablo", "Overwatch", "Nexus"]]
            r_count = len(active_roles)
            f_count = len(active_frans)
            
            icon_to_show = None
            if r_count >= 2: icon_to_show = 'ROLE'
            elif r_count == 1 and f_count == 0: icon_to_show = 'FRANCHISE'
            elif f_count >= 2: icon_to_show = 'FRANCHISE'
            elif f_count == 1 and r_count == 0: icon_to_show = 'ROLE'
            elif r_count >= 1 and f_count >= 1: icon_to_show = 'ROLE'
            
            if icon_to_show:
                icon_file = None
                role_icon_map = {
                    'TANK': 'tank_card_icon.png', 'BRUISER': 'bruiser_card_icon.png',
                    'MELEE ASSASSIN': 'melee_assassin_card_icon.png', 'RANGED ASSASSIN': 'ranged_assassin_card_icon.png',
                    'HEALER': 'healer_card_icon.png', 'SUPPORT': 'support_card_icon.png'
                }
                if icon_to_show == 'ROLE' and role in role_icon_map:
                    icon_file = role_icon_map[role]
                elif icon_to_show == 'FRANCHISE' and fran:
                    icon_file = f"{fran}.png"
                
                if icon_file:
                    ipath = os.path.join(BASE_DIR, "heroes-images-master", "Role", icon_file)
                    if os.path.exists(ipath):
                        filter_icon_lbl = QLabel(container)
                        filter_icon_lbl.setPixmap(QPixmap(ipath).scaled(24, 24, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                        filter_icon_lbl.setGeometry(PORTRAIT_SIZE - 24, 0, 24, 24)
                        filter_icon_lbl.setStyleSheet("background: transparent;")
                        filter_icon_lbl.show()

            container.show()
            max_y = max(max_y, cy + PORTRAIT_SIZE + 30)

        self.grid_container.setMinimumSize(int(WIN_W - 20), int(max_y))

    def _build_detail_page(self, key):
        page = QWidget()
        page.setStyleSheet(f"background-color: {BG};")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        hero_data  = self.td.get(key, {})
        name       = hero_data.get('name', {}).get(LANG, key)
        name_en    = hero_data.get('name', {}).get('en', key)
        role       = hero_data.get('role', '')
        role_label = self._roles.get(role, {}).get(LANG, role)
        color      = ROLE_COLORS.get(role, ROLE_COLORS[''])

        guide_key = self._guide_map.get(key)
        guide     = self.gd.get(guide_key, {}) if guide_key else {}

        # Top bar
        top_container = QWidget()
        top_layout = QHBoxLayout(top_container)
        top_layout.setContentsMargins(14, 14, 14, 14)
        top_layout.setSpacing(10)
        
        left_panel = QWidget()
        left_panel.setStyleSheet(f"background-color: {color}; border-radius: 8px;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(14, 14, 14, 14)
        left_layout.setSpacing(10)
        
        btn_back = QPushButton("◀ 返回英雄列表")
        btn_back.setStyleSheet(f"background: transparent; color: white; font-weight: bold; font-size: 10pt; border: none;")
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_back.clicked.connect(self._show_grid)
        left_layout.addWidget(btn_back, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        info_layout = QHBoxLayout()
        info_layout.setSpacing(15)

        big_pixmap = self._portrait_large.get(key)
        if big_pixmap:
            lbl_img = QLabel()
            lbl_img.setPixmap(big_pixmap)
            info_layout.addWidget(lbl_img, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(5)

        lbl_name = QLabel(name)
        lbl_name.setStyleSheet("color: white; font-weight: bold; font-size: 20pt; background: transparent;")
        text_layout.addWidget(lbl_name, alignment=Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignLeft)
        
        lbl_sub = QLabel(f"{name_en}  ·  {role_label}")
        lbl_sub.setStyleSheet("color: #ccddff; font-size: 10pt; background: transparent;")
        text_layout.addWidget(lbl_sub, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        url = guide.get('url', '')
        if url:
            text_layout.addSpacing(10)
            lbl_url = ClickableLabel(url)
            lbl_url.setStyleSheet("color: #aabbdd; font-size: 9pt; background: transparent;")
            lbl_url.setCursor(Qt.CursorShape.PointingHandCursor)
            lbl_url.clicked.connect(lambda: webbrowser.open(url))
            text_layout.addWidget(lbl_url, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        text_layout.addStretch()
        info_layout.addLayout(text_layout)
        info_layout.addStretch()
        
        left_layout.addLayout(info_layout)

        top_layout.addWidget(left_panel)
        
        exp = guide.get('explanations', {})
        overview = exp.get('overview', '')
        if overview:
            if '  ' in overview:
                overview = re.sub(r' {2,}', f"{name}", overview)

            right_panel = QWidget()
            right_panel.setStyleSheet(f"background-color: {color}; border-radius: 8px;")
            right_layout = QVBoxLayout(right_panel)
            right_layout.setContentsMargins(14, 14, 14, 14)
            
            ov_title = QLabel('📋 ' + self._ui.get('overview', '概述'))
            ov_title.setStyleSheet("color: white; font-weight: bold; font-size: 11pt; background: transparent;")
            right_layout.addWidget(ov_title)
            
            ov_text = QTextBrowser()
            ov_text.setStyleSheet(f"background: transparent; color: white; border: none; font-size: 10pt; text-align: left;")
            ov_text.setHtml(self._colorized_html(clean_text(overview)))
            ov_text.setMaximumHeight(80)
            right_layout.addWidget(ov_text)
            
            top_layout.addWidget(right_panel, stretch=1)

        layout.addWidget(top_container)

        # Body
        body_widget = QWidget()
        body_layout = QHBoxLayout(body_widget)
        body_layout.setContentsMargins(12, 10, 12, 10)
        
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFixedWidth(420)
        left_scroll.setStyleSheet(f"QScrollArea {{ border: none; background-color: {BG}; }}")
        left_container = QWidget()
        left_container.setStyleSheet(f"background-color: {BG};")
        left_layout = QVBoxLayout(left_container)
        self._fill_left(left_layout, guide)
        left_scroll.setWidget(left_container)
        body_layout.addWidget(left_scroll)

        right_scroll = QScrollArea()
        right_scroll.setWidgetResizable(True)
        right_scroll.setStyleSheet(f"QScrollArea {{ border: none; background-color: {PANEL_BG}; }}")
        right_container = QWidget()
        right_container.setStyleSheet(f"background-color: {PANEL_BG};")
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(10, 8, 10, 20)
        self._fill_right(right_layout, guide, key)
        right_scroll.setWidget(right_container)
        body_layout.addWidget(right_scroll)

        layout.addWidget(body_widget)
        return page

    def _colorized_html(self, text):
        html = text.replace('\n', '<br>')
        for h_name, h_color in sorted(self._hero_colors.items(), key=lambda x: len(x[0]), reverse=True):
            if h_name in html:
                html = html.replace(h_name, f'<span style="color: {h_color}; font-weight: bold;">{h_name}</span>')
        return html

    def _section_header(self, layout, text, color=ACCENT):
        hdr = QWidget()
        l = QHBoxLayout(hdr)
        l.setContentsMargins(0, 8, 0, 2)
        lbl = QLabel(text)
        lbl.setStyleSheet(f"color: {color}; font-size: 14pt; font-weight: bold;")
        l.addWidget(lbl)
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet(f"color: {color}; background-color: {color};")
        l.addWidget(line)
        layout.addWidget(hdr)

    def _fill_left(self, layout, guide):
        def add_bullet(parent_layout, bullet, text, fg):
            w = QWidget()
            w.setStyleSheet(f"background-color: {CARD_BG};")
            l = QHBoxLayout(w)
            l.setContentsMargins(4, 2, 4, 2)
            lbl_b = QLabel(bullet)
            lbl_b.setStyleSheet(f"color: {fg}; font-size: 10pt; background: transparent;")
            lbl_b.setAlignment(Qt.AlignmentFlag.AlignTop)
            l.addWidget(lbl_b)
            
            lbl_t = QLabel(text)
            lbl_t.setWordWrap(True)
            lbl_t.setTextFormat(Qt.TextFormat.RichText)
            lbl_t.setText(self._colorized_html(text))
            lbl_t.setStyleSheet(f"color: {fg}; font-size: 10pt; background: transparent;")
            l.addWidget(lbl_t)
            l.setStretch(1, 1)
            parent_layout.addWidget(w)

        pc = guide.get('pros_and_cons', {})
        strengths  = pc.get('strengths', [])
        weaknesses = pc.get('weaknesses', [])

        if strengths or weaknesses:
            self._section_header(layout, '⚖️ ' + self._ui.get('pros_and_cons', '優缺點'))
            
            if strengths:
                sf = QWidget()
                sf.setStyleSheet(f"background-color: {CARD_BG}; border-radius: 4px;")
                s_layout = QVBoxLayout(sf)
                s_layout.setContentsMargins(6, 6, 6, 6)
                lbl = QLabel('✅ ' + self._ui.get('strengths', '優勢'))
                lbl.setStyleSheet(f"color: {GREEN}; font-weight: bold; font-size: 12pt; background: transparent;")
                s_layout.addWidget(lbl)
                for s in strengths:
                    add_bullet(s_layout, "• ", clean_text(s), TEXT)
                layout.addWidget(sf)

            if weaknesses:
                wf = QWidget()
                wf.setStyleSheet(f"background-color: {CARD_BG}; border-radius: 4px;")
                w_layout = QVBoxLayout(wf)
                w_layout.setContentsMargins(6, 6, 6, 6)
                lbl = QLabel('❌ ' + self._ui.get('weaknesses', '劣勢'))
                lbl.setStyleSheet(f"color: {RED}; font-weight: bold; font-size: 12pt; background: transparent;")
                w_layout.addWidget(lbl)
                for w in weaknesses:
                    add_bullet(w_layout, "• ", clean_text(w), TEXT)
                layout.addWidget(wf)

        exp = guide.get('explanations', {})
        tips = exp.get('tips_and_tricks', [])
        if tips:
            self._section_header(layout, '💡 ' + self._ui.get('tips_and_tricks', '技巧與提示'))
            tf = QWidget()
            tf.setStyleSheet(f"background-color: {CARD_BG}; border-radius: 4px;")
            t_layout = QVBoxLayout(tf)
            t_layout.setContentsMargins(8, 6, 8, 6)
            for t in tips[:6]:
                add_bullet(t_layout, "▸ ", clean_text(t), '#bbbbee')
            layout.addWidget(tf)

        layout.addStretch()

    def _fill_right(self, layout, guide, key):
        builds = guide.get('builds', [])

        talent_lookup = {}
        hero_data = self.td.get(key, {})
        for lvl, t_list in hero_data.get('talents', {}).items():
            for t in t_list:
                def add_to_lookup(val):
                    if val and isinstance(val, str):
                        talent_lookup[val.lower().strip()] = t
                
                add_to_lookup(t.get('nameId'))
                add_to_lookup(t.get('buttonId'))
                add_to_lookup(t.get('name', {}).get('en'))
                add_to_lookup(t.get('name', {}).get('zh-tw'))
                add_to_lookup(t.get('name', {}).get('zh-cn'))

        hdr = QWidget()
        h_layout = QHBoxLayout(hdr)
        h_layout.setContentsMargins(0, 0, 0, 10)
        
        lbl_title = QLabel('🛡️ ' + self._ui.get('builds', '推薦流派'))
        lbl_title.setStyleSheet(f"color: {ACCENT}; font-size: 16pt; font-weight: bold;")
        h_layout.addWidget(lbl_title)
        
        chk_simple = QCheckBox("簡易模式")
        chk_simple.setChecked(self._overlay_simple_mode)
        chk_simple.setStyleSheet("color: white; spacing: 5px;")
        chk_simple.stateChanged.connect(lambda state: self._update_overlay_mode('simple', state))
        h_layout.addWidget(chk_simple)
        
        lbl_alpha = QLabel("透明度:")
        lbl_alpha.setStyleSheet("color: #8888bb; font-size: 9pt;")
        h_layout.addWidget(lbl_alpha)
        
        sl_alpha = QSlider(Qt.Orientation.Horizontal)
        sl_alpha.setRange(20, 100)
        sl_alpha.setValue(self._overlay_alpha)
        sl_alpha.setFixedWidth(80)
        sl_alpha.valueChanged.connect(lambda v: self._update_overlay_mode('alpha', v))
        h_layout.addWidget(sl_alpha)
        
        lbl_scale = QLabel("大小:")
        lbl_scale.setStyleSheet("color: #8888bb; font-size: 9pt;")
        h_layout.addWidget(lbl_scale)
        
        sl_scale = QSlider(Qt.Orientation.Horizontal)
        sl_scale.setRange(50, 150)
        sl_scale.setValue(self._overlay_scale)
        sl_scale.setFixedWidth(80)
        sl_scale.valueChanged.connect(lambda v: self._update_overlay_mode('scale', v))
        h_layout.addWidget(sl_scale)
        
        chk_bg = QCheckBox("背景")
        chk_bg.setChecked(self._overlay_bg_visible)
        chk_bg.setStyleSheet("color: white; spacing: 5px;")
        chk_bg.stateChanged.connect(lambda state: self._update_overlay_mode('bg', state))
        h_layout.addWidget(chk_bg)
        
        chk_border = QCheckBox("邊框")
        chk_border.setChecked(self._overlay_border_visible)
        chk_border.setStyleSheet("color: white; spacing: 5px;")
        chk_border.stateChanged.connect(lambda state: self._update_overlay_mode('border', state))
        h_layout.addWidget(chk_border)

        h_layout.addStretch()
        layout.addWidget(hdr)

        if not builds:
            l = QLabel("（暫無流派資料）")
            l.setStyleSheet("color: #8888bb; font-size: 12pt;")
            layout.addWidget(l)
            layout.addStretch()
            return

        LEVEL_COLORS = {
            '等級 1': '#7070a0', '等級 4': '#6080b0', '等級 7': '#5090c0',
            '等級 10': '#c0a000', '等級 13': '#c07030', '等級 16': '#c05050',
            '等級 20': '#a020c0',
        }

        for build in builds:
            bname = build.get('name', 'Recommended Build')
            
            bcard = QWidget()
            bcard.setObjectName("BuildCard")
            bcard.setStyleSheet(f"#BuildCard {{ background-color: {CARD_BG}; border-radius: 4px; border: none; }}")
            b_layout = QVBoxLayout(bcard)
            b_layout.setContentsMargins(10, 8, 10, 8)

            lbl_bname = QLabel(f"【 {bname} 】")
            lbl_bname.setStyleSheet(f"color: {GOLD}; font-size: 13pt; font-weight: bold; background: transparent;")
            b_layout.addWidget(lbl_bname)

            desc = clean_text(build.get('description', ''))
            if desc:
                short = desc[:220].rsplit(' ', 1)[0] + '…' if len(desc) > 220 else desc
                lbl_desc = QLabel(short)
                lbl_desc.setWordWrap(True)
                lbl_desc.setTextFormat(Qt.TextFormat.RichText)
                lbl_desc.setText(self._colorized_html(short))
                lbl_desc.setStyleSheet(f"color: {SUBTEXT}; font-size: 11pt; background: transparent;")
                b_layout.addWidget(lbl_desc)

            for tier in build.get('talents', []):
                lvl = tier.get('level', '')
                rec = tier.get('recommended', '')
                sit = tier.get('situational', [])
                lcolor = LEVEL_COLORS.get(lvl, '#666688')

                row = QWidget()
                row.setStyleSheet("background: transparent;")
                r_layout = QHBoxLayout(row)
                r_layout.setContentsMargins(0, 1, 0, 1)

                lbl_lvl = QLabel(lvl)
                lbl_lvl.setStyleSheet(f"background-color: {lcolor}; color: white; font-weight: bold; font-size: 10pt; border-radius: 2px;")
                lbl_lvl.setFixedWidth(60)
                lbl_lvl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                r_layout.addWidget(lbl_lvl)

                def add_talent_icon(talent_str, is_sit=False):
                    match = re.search(r'\(([^)]+)\)', talent_str)
                    search_key = match.group(1).lower().strip() if match else talent_str.lower().strip()
                    
                    t_data = talent_lookup.get(search_key)
                    if not t_data:
                        for k, v in talent_lookup.items():
                            if search_key in k or k in search_key:
                                t_data = v
                                break

                    if t_data:
                        icon_name = t_data.get('icon')
                        icon_path = os.path.join(BASE_DIR, "heroes-images-master", "abilitytalents", icon_name)
                        if icon_path in self._talent_images:
                            icon_lbl = QLabel()
                            icon_lbl.setPixmap(self._talent_images[icon_path])
                            zh_name = t_data.get('name', {}).get(LANG, search_key.title())
                            desc = t_data.get('fullDesc', {}).get(LANG, '')
                            icon_lbl.setToolTip(f"<b>{zh_name}</b>" + (" (備選)" if is_sit else "") + f"<br>{desc}")
                            r_layout.addWidget(icon_lbl)
                            return True
                    return False

                if not add_talent_icon(rec):
                    lbl_rec = QLabel(rec)
                    lbl_rec.setStyleSheet(f"color: {GOLD}; font-weight: bold; font-size: 14pt; background: transparent;")
                    r_layout.addWidget(lbl_rec)

                if sit:
                    lbl_sep = QLabel(' | ')
                    lbl_sep.setStyleSheet("color: #555577; font-size: 14pt; background: transparent;")
                    r_layout.addWidget(lbl_sep)
                    for s in sit:
                        if not add_talent_icon(s, is_sit=True):
                            lbl_sit = QLabel(s)
                            lbl_sit.setStyleSheet("color: #9999cc; font-size: 13pt; background: transparent;")
                            r_layout.addWidget(lbl_sit)

                r_layout.addStretch()
                b_layout.addWidget(row)

            # Click to spawn floating overlay
            class ClickFilter(QWidget):
                def __init__(self, parent, callback):
                    super().__init__(parent)
                    self.callback = callback
                    parent.installEventFilter(self)
                def eventFilter(self, obj, event):
                    if event.type() == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
                        self.callback()
                        return True
                    return False

            ClickFilter(bcard, lambda b=build, tl=talent_lookup, w=bcard: self._toggle_build_overlay(b, tl, widget=w))
            bcard.setCursor(Qt.CursorShape.PointingHandCursor)
            
            layout.addWidget(bcard)
            
        layout.addStretch()

    def _update_overlay_mode(self, mode_type, value):
        if mode_type == 'simple': self._overlay_simple_mode = bool(value)
        elif mode_type == 'alpha': self._overlay_alpha = value
        elif mode_type == 'scale': self._overlay_scale = value
        elif mode_type == 'bg': self._overlay_bg_visible = bool(value)
        elif mode_type == 'border': self._overlay_border_visible = bool(value)

        if self._current_build_overlay:
            if mode_type == 'alpha':
                self._current_build_overlay.setWindowOpacity(self._overlay_alpha / 100.0)
            else:
                self._refresh_overlay()

    def _refresh_overlay(self):
        if getattr(self, '_current_build_data', None):
            self._toggle_build_overlay(self._current_build_data['build'], self._current_build_data['lookup'], True)

    def _toggle_build_overlay(self, build, talent_lookup, is_refresh=False, widget=None):
        if self._current_build_overlay and not is_refresh:
            is_same = (widget is not None and getattr(self, '_current_bcard', None) == widget)
            
            self._current_build_overlay.close()
            self._current_build_overlay = None
            self._current_build_data = None
            
            if getattr(self, '_current_bcard', None):
                self._current_bcard.setStyleSheet(f"#BuildCard {{ background-color: {CARD_BG}; border-radius: 4px; border: none; }}")
                self._current_bcard = None

            if is_same:
                return

        if self._current_build_overlay:
            geom = self._current_build_overlay.geometry()
            self._current_build_overlay.close()
        else:
            geom = None

        if widget:
            if self._current_bcard:
                self._current_bcard.setStyleSheet(f"#BuildCard {{ background-color: {CARD_BG}; border-radius: 4px; border: none; }}")
            self._current_bcard = widget
            widget.setStyleSheet(f"#BuildCard {{ background-color: {CARD_BG}; border-radius: 4px; border: 2px solid {GOLD}; }}")

        self._current_build_data = {'build': build, 'lookup': talent_lookup}
        
        overlay = FramelessOverlay(self._overlay_bg_visible, self._overlay_border_visible, self._overlay_alpha)
        self._current_build_overlay = overlay
        
        layout = overlay.layout.itemAt(0).widget().layout()
        if not layout:
            layout = QVBoxLayout(overlay.container)
            layout.setContentsMargins(10, 10, 10, 10)
            layout.setSpacing(4)
        
        sc = self._overlay_scale / 100.0
        simple = self._overlay_simple_mode

        if not simple:
            bname = build.get('name', 'Recommended Build')
            lbl_title = QLabel(bname)
            lbl_title.setStyleSheet(f"color: {GOLD}; font-weight: bold; font-size: {int(12*sc)}pt; background: transparent;")
            layout.addWidget(lbl_title)

        for tier in build.get('talents', []):
            lvl = tier.get('level', '')
            rec = tier.get('recommended', '')
            sit = tier.get('situational', []) if not simple else []

            row = QWidget()
            row.setStyleSheet("background: transparent;")
            r_layout = QHBoxLayout(row)
            r_layout.setContentsMargins(0, 0, 0, 0)
            
            if simple:
                m = re.search(r'\d+', lvl)
                lvl_text = m.group(0) if m else lvl
                lbl_lvl = QLabel(lvl_text)
                lbl_lvl.setStyleSheet(f"color: {GOLD}; font-weight: bold; font-size: {int(10*sc)}pt;")
                lbl_lvl.setFixedWidth(int(24 * sc))
                lbl_lvl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            else:
                lvl_text = lvl
                lbl_lvl = QLabel(lvl_text)
                lbl_lvl.setStyleSheet(f"background-color: #444466; color: white; font-weight: bold; font-size: {int(10*sc)}pt; border-radius: 2px;")
                lbl_lvl.setFixedWidth(int(60*sc))
                lbl_lvl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            r_layout.addWidget(lbl_lvl)

            def add_talent_icon(talent_str, is_sit=False):
                match = re.search(r'\(([^)]+)\)', talent_str)
                search_key = match.group(1).lower().strip() if match else talent_str.lower().strip()
                t_data = talent_lookup.get(search_key)
                if not t_data:
                    for k, v in talent_lookup.items():
                        if search_key in k or k in search_key:
                            t_data = v
                            break
                if t_data:
                    icon_name = t_data.get('icon')
                    icon_path = os.path.join(BASE_DIR, "heroes-images-master", "abilitytalents", icon_name)
                    if icon_path in self._talent_images:
                        pixmap = self._talent_images[icon_path]
                        if sc != 1.0:
                            pixmap = pixmap.scaled(int(32*sc), int(32*sc), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                        icon_lbl = HoverLabel()
                        icon_lbl.setPixmap(pixmap)
                        icon_lbl.setStyleSheet("background: transparent;")
                        zh_name = t_data.get('name', {}).get(LANG, search_key.title())
                        desc = clean_text(t_data.get('fullDesc', {}).get(LANG, ''))
                        desc = re.sub(r'!\s*(任務[：:]|獎勵[：:]|Quest:|Reward:)', r'\1', desc)
                        icon_lbl.setToolTip(f"<b>{zh_name}</b>" + (" (備選)" if is_sit else "") + f"<br>{desc}")
                        r_layout.addWidget(icon_lbl)
                        return True
                return False

            if not add_talent_icon(rec):
                lbl_rec = HoverLabel(rec)
                lbl_rec.setStyleSheet(f"color: white; font-weight: bold; font-size: {int(10*sc)}pt; background: transparent;")
                t_data = talent_lookup.get(rec.lower().strip())
                if t_data:
                    zh_name = t_data.get('name', {}).get(LANG, rec)
                    desc = clean_text(t_data.get('fullDesc', {}).get(LANG, ''))
                    desc = re.sub(r'!\s*(任務[：:]|獎勵[：:]|Quest:|Reward:)', r'\1', desc)
                    lbl_rec.setToolTip(f"<b>{zh_name}</b><br>{desc}")
                r_layout.addWidget(lbl_rec)

            if sit:
                lbl_sep = QLabel('|')
                lbl_sep.setStyleSheet(f"color: #555577; font-size: {int(10*sc)}pt; background: transparent;")
                r_layout.addWidget(lbl_sep)
                for s in sit:
                    if not add_talent_icon(s, True):
                        lbl_sit = HoverLabel(s)
                        lbl_sit.setStyleSheet(f"color: #9999cc; font-size: {int(10*sc)}pt; background: transparent;")
                        t_data = talent_lookup.get(s.lower().strip())
                        if t_data:
                            zh_name = t_data.get('name', {}).get(LANG, s)
                            desc = clean_text(t_data.get('fullDesc', {}).get(LANG, ''))
                            desc = re.sub(r'!\s*(任務[：:]|獎勵[：:]|Quest:|Reward:)', r'\1', desc)
                            lbl_sit.setToolTip(f"<b>{zh_name}</b> (備選)<br>{desc}")
                        r_layout.addWidget(lbl_sit)

            r_layout.addStretch()
            layout.addWidget(row)

        overlay.adjustSize()
        if geom:
            overlay.move(geom.topLeft())
        else:
            overlay.move(50, 100)
        overlay.show()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    overlay = HotsOverlay()
    overlay.show()
    sys.exit(app.exec())
