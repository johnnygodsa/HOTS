# HOTS 新版使用者簡易說明

## 這是什麼
`HOTS-main` 是一個新版《暴雪英霸（Heroes of the Storm）》英雄資訊工具，重點在於：
- 更現代化的資料結構與執行流程
- 可直接使用本地英雄資料與天賦對照資料
- 保留可重用資源（圖片、字型、三語天賦資料）

## 新版特色
1. 單一主程式：以 `hots_modern.py` 為核心。
2. 一鍵執行：可用 `run_hots_modern.bat` 直接啟動。
3. 可打包：可用 `build_modern_bundle.bat` 建立發佈檔。
4. 多語資料可用：
   - `hots_heroes_data_zh-cn.json`
   - `hots_heroes_data_zh-tw.json`
   - `hots_heroes_data_en.json`
5. 天賦三語對照：`hots_trilingual_talents.json` 可作為專有名詞對照來源。
6. 圖片資源完整：`heroes-images-master/` 可直接供顯示使用。

## 目錄重點
- `hots_modern.py`：新版主程式。
- `run_hots_modern.bat`：啟動新版。
- `build_modern_bundle.bat`：打包新版。
- `dist/`：打包輸出（如已建立）。
- `heroes-images-master/`：英雄與技能圖片資源。
- `tools/`：新版相關工具腳本。

## 快速開始
1. 安裝依賴：
   ```powershell
   py -m pip install -r requirements.txt
   ```
2. 啟動程式：
   ```powershell
   .\run_hots_modern.bat
   ```
3. 若需打包：
   ```powershell
   .\build_modern_bundle.bat
   ```

## 資料說明
- 英雄資料以 JSON 檔提供，方便後續維護或二次開發。
- 天賦與技能專有名詞建議優先以 `hots_trilingual_talents.json` 對齊。
- 若要更新中文描述，可在不破壞專有名詞一致性的前提下更新各語系 JSON。

## 注意事項
- 若你要重新產生或覆蓋語系資料，建議先備份現有 JSON。
- 打包前請先確認本地 Python 與依賴版本可正常執行 `hots_modern.py`。
