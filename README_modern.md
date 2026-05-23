# HOTS Modern Guide

新版入口是 `hots_modern.py`，啟動方式：

```powershell
.\run_hots_modern.bat
```

主要改善：

- 不再啟動時一次載入全部 1000+ 天賦圖示，改成打開英雄詳情時按需載入。
- 英雄搜尋與篩選改成短延遲 debounce，並重用英雄卡片，減少點擊與輸入時的卡頓。
- 重寫文字清理，移除 HOTS 資料中的 `<c>`, `<n/>`, `~~0.04~~` 等標記與中英混排多餘空白。
- 重新規劃 GUI：主畫面是英雄牆與篩選列，詳情頁集中顯示概述、優缺點、技巧與推薦流派。
- 點擊流派會產生可拖曳、可調透明度/大小/背景/邊框的浮窗。
- 支援繁中、簡中、英文即時切換；簡中攻略讀取 `hots_heroes_data_zh-cn.json`，英文攻略讀取 `hots_heroes_data_en.json`。
- 英文攻略資料可用 `py tools\scrape_icy_veins_en.py` 從 Icy Veins 重新產生，英雄/職責/天賦名稱與天賦說明仍以 `hots_trilingual_talents.json` 為準。

原本的 `hots_overlay.py` 保留不動，可以作為舊版比較或回退。
