# HOTS Modern Rust 使用說明

## 專案內容
這個版本已改為 Rust，並移除原本 Python 程式碼。
保留內容以 Rust 執行與資料資源為主：
- Rust 原始碼：`src/`
- 專案設定：`Cargo.toml`, `Cargo.lock`
- 英雄與天賦資料：
  - `hots_heroes_data_zh-tw.json`
  - `hots_heroes_data_zh-cn.json`
  - `hots_CN.json`
  - `hots_trilingual_talents.json`
- 圖片資源：`heroes-images-master/`（已清除未使用圖片）

## 執行（開發模式）
```powershell
cargo run
```

## 編譯（Release）
```powershell
cargo build --release
```

編譯完成後執行檔位置：
- `target\release\hots-modern-rust.exe`

## 目前功能
- 繁中 / 簡中切換
- 英雄搜尋與清單瀏覽
- 顯示攻略中的優缺點、概述/技巧
- 顯示推薦流派與天賦層級資訊

## 備註
- 這是 Rust 版本的 MVP GUI，資料來源直接使用現有 JSON。
- 若要進一步補齊舊版所有互動細節（例如浮動疊窗等），可在此基礎持續擴充。
