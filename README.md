# Cap Atlas 市值地圖集

把全球市值最高的公司畫成一座座島：成長史、各產品營收、員工、供應鏈，每個數字附來源。

網站：https://skywitness.github.io/Cap-Atlas/

## 結構

| 路徑 | 內容 |
|---|---|
| `data/_companies.json` | 公司清單：市值、產業、島形、顏色。網站與算圖程式都讀這個檔 |
| `data/{slug}.json` | 每家公司一個檔，頁面上的文字與數字都從這裡來 |
| `data/{slug}.ext.json` | 擴充資料：據點座標、關鍵技術與示意圖、員工福利、競爭對手、股東、資本配置、併購、環境足跡、常見問題、冷知識。沒有這個檔也能跑，頁面會少那些區塊 |
| `data/_marketcap.json` | 市值查核紀錄 |
| `src/meta.mjs` | 插圖圖說、拆解圖與技術剖析圖的編號說明、產業圖解 |
| `src/world.json` | 世界地圖底圖（Natural Earth 110m，Equal Earth 投影） |
| `src/site.css`、`src/site.js` | 樣式與互動 |
| `build.mjs` | 靜態網站產生器，沒有相依套件 |
| `scripts/check.mjs`、`scripts/check-ext.mjs` | 檢查公司資料檔與擴充檔的格式 |
| `art/*.py` | 插畫的 Blender 程式：`islands.py` 島、`scenes.py` 起點與拆解與員工、`tech.py` 技術剖析、`icons.py` 示意圖小圖示 |
| `assets/img/` | 算好的插畫（WebP）與標籤座標（JSON） |

推到 `main`，GitHub Actions 會自動重建並發布。本機預覽：

```bash
node build.mjs && npx http-server dist
```

## 新增一家公司

首頁島群、排名、產業篩選、比較、供應商矩陣都會自動更新，不用改版面，也不限產業。

1. `data/_companies.json` 加一筆：`label`（畫在島上的英文名）、`cap`（兆美元）、`industry`、顏色與 `seed`（任意整數，決定島的外形）。`shape` 可用 `round`、`hex`、`chip`、`window`、`twin`、`bubble`、`battery`、`drop`、`coin`、`pill`、`store`、`taiwan`，或 `null` 為自然島形。
2. 新增 `data/{slug}.json`（必要）與 `data/{slug}.ext.json`（擴充，建議）。照著現有檔案寫，再檢查：

```bash
node scripts/check.mjs {slug} && node scripts/check-ext.mjs {slug}
```

3. 算島。沒寫專屬地標也能跑，會先用通用的大樓，名稱寫在大看板上；要專屬造型就在 `art/islands.py` 加一個同名函式（主角，用 `name_on()` 把名稱寫在造型上）與 `ex_{slug}`（配角）。

```bash
python art/islands.py {slug} && python art/scenes.py crowd-{slug}
```

4. 可省略：`src/meta.mjs` 的 `MARKS`、`ORIGIN`、`BUILD`、`TECHPARTS` 圖說，以及 `art/scenes.py` 的 `origin_{slug}`、`build_{slug}` 與 `art/tech.py` 的同名函式。沒有的圖網站會自動略過。

供應鏈不一定要用科技業的分類。`supply.upstream[].tier` 可以寫任何名稱（例如「探勘」「煉製」「資金來源」），段落標題也能用 `supply.labels` 改寫：`title`、`upstream`、`downstream`、`customers`、`local`。

技術示意圖不用畫圖：在擴充檔的 `tech[].diagram` 選一種類型（`flow`、`hub`、`layers`、`compare`、`bars`），指定小圖示名稱即可，可用的名稱列在 `scripts/check-ext.mjs`。

## 島的階梯

第一階是 100 億美元，每高一階市值大一倍（`levels()`，在 `art/kit.py`）。市值變動時改 `data/_companies.json` 的 `cap`，再重算那座島。

## 重新算圖

需要 Python 3.13。設 `ATLAS_QUICK=1` 可以先出低解析度預覽。

```bash
pip install bpy pillow numpy
```

```bash
python art/islands.py all
```

## 說明

內容由 AI 協助蒐集與撰寫，引用數字前請點各頁來源核對。不是投資建議。島上的字型是 [Nunito](https://github.com/googlefonts/nunito)（OFL 授權）。
