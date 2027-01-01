# Cap Atlas 市值地圖集

把世界上的大公司畫成一座座島：成長史、各產品營收、員工、供應鏈，每個數字附來源。

網站：https://skywitness.github.io/Cap-Atlas/

## 結構

| 路徑 | 內容 |
|---|---|
| `data/_companies.json` | 公司清單：市值、產業、島形、顏色。網站與算圖程式都讀這個檔 |
| `data/{slug}.json` | 每家公司一個檔，頁面上的文字與數字都從這裡來 |
| `data/{slug}.ext.json` | 擴充資料：據點座標、關鍵技術與示意圖、員工福利、競爭對手、股東、資本配置、併購、環境足跡、常見問題、冷知識。沒有這個檔也能跑，頁面會少那些區塊 |
| `data/{slug}.pics.json` | 配圖：每一段文字配哪個 3D 道具。時期、產品會組成場景，其他當小圖示 |
| `data/{slug}.events.json` | 大事月曆：接下來的財報日、新品、開庭、新工廠，每則附來源。日期可以只寫到月、季、半年或年 |
| `data/_life.json` | 生活場景的熱點：畫面上哪個東西對應哪家公司。座標由算圖時的 `anchor()` 自動產生 |
| `data/_props.json` | 可用道具的名稱與中文說明 |
| `data/_marketcap.json` | 市值查核紀錄 |
| `src/meta.mjs` | 插圖圖說、拆解圖與技術剖析圖的編號說明、產業圖解 |
| `src/world.json` | 世界地圖底圖（Natural Earth 110m，Equal Earth 投影） |
| `src/site.css`、`src/site.js` | 樣式與互動 |
| `build.mjs` | 靜態網站產生器，沒有相依套件 |
| `scripts/check.mjs`、`check-ext.mjs`、`check-pics.mjs`、`check-events.mjs`、`check-links.mjs` | 檢查資料檔、擴充檔、配圖檔、大事檔與站內連結 |
| `art/*.py` | 插畫的 Blender 程式：`islands.py`、`islands2.py`～`islands4.py` 島；`scenes.py`、`scenes2.py`～`scenes4.py` 起點、拆解與員工小人；`tech.py`、`tech2.py`～`tech4.py` 技術剖析；`life.py` 生活場景與月曆頁首；`icons.py`、`props.py` 道具；`vignettes.py` 時期小島與產品台（由道具自動組成）；`places.py` 總部、工作現場、各國地標、頁首與硬幣圖；`thumbs.py` 縮圖 |
| `assets/img/` | 算好的插畫（WebP）與標籤座標（JSON） |

推到 `main`，GitHub Actions 會自動重建並發布。本機預覽：

```bash
node build.mjs && npx http-server dist
```

## 新增一家公司

首頁島群、排名、產業篩選、比較、供應商名單都會自動更新，不用改版面，也不限產業。

1. `data/_companies.json` 加一筆：`label`（畫在島上的英文名）、`cap`（兆美元；不是美股收盤日就加 `capAsOf`，未上市加 `"private": true`）、`industry`、顏色與 `seed`（任意整數，決定島的外形）。`shape` 可用 `round`、`hex`、`chip`、`window`、`twin`、`bubble`、`battery`、`drop`、`coin`、`pill`、`store`、`taiwan`、`fold`、`gear`、`cloud`、`dimm`、`chiplet`、`drum`、`cap`、`gem`、`card`、`dpad`、`star`、`carbody`、`hull`、`lens`、`nest`、`plane`、`qr`、`blade`、`note`、`bite`、`wave`、`keycap`、`tri`、`potato`、`track`、`soapbar`、`sunray`、`puzzle`、`shirt`、`australia`、`lotus`、`southam`、`onigiri`、`shield`，或 `null` 為自然島形。
2. 新增 `data/{slug}.json`（必要）與 `data/{slug}.ext.json`（擴充，建議）。照著現有檔案寫。`data/{slug}.pics.json` 替每段文字挑道具，網站會自動長出圖片。`data/{slug}.events.json` 是月曆事件（建議）。再檢查：

```bash
node scripts/check.mjs {slug} && node scripts/check-ext.mjs {slug} && node scripts/check-pics.mjs {slug} && node scripts/check-events.mjs {slug}
```

3. 算島。沒寫專屬地標也能跑，會先用通用的大樓，名稱寫在大看板上；要專屬造型就在 `art/islands.py` 加一個同名函式（主角，用 `name_on()` 把名稱寫在造型上）與 `ex_{slug}`（配角）。

```bash
python art/islands.py {slug} && python art/scenes.py crowd-{slug} && python art/vignettes.py era-{slug} prod-{slug} && python art/places.py mix-{slug} keep-{slug} && python art/thumbs.py
```

4. 可省略：`src/meta.mjs` 的 `MARKS`、`ORIGIN`、`BUILD`、`TECHPARTS` 圖說，以及 `art/scenes.py` 的 `origin_{slug}`、`build_{slug}` 、`art/tech.py` 的同名函式，還有 `art/places.py` 的 `hq_{slug}` 與 `work_{slug}`。沒有的圖網站會自動略過。
5. 生活場景：在 `art/life.py` 的場景裡加一個道具與 `anchor()`，再到 `data/_life.json` 加一筆熱點。產生網站時會提醒還有哪家公司沒出現在場景裡。

供應鏈不一定要用科技業的分類。`supply.upstream[].tier` 可以寫任何名稱（例如「探勘」「煉製」「資金來源」），段落標題也能用 `supply.labels` 改寫：`title`、`upstream`、`downstream`、`customers`、`local`。

技術示意圖不用畫圖：在擴充檔的 `tech[].diagram` 選一種類型（`flow`、`hub`、`layers`、`compare`、`bars`），指定小圖示名稱即可，可用的名稱列在 `data/_props.json`。

## 島的階梯

第一階是 100 億美元，每高一階市值大一倍（`levels()`，在 `art/kit.py`）。市值變動時改 `data/_companies.json` 的 `cap`，再重算那座島。過期的月曆事件不用刪，網頁會依日期自動收起來，記得補上新的。財報更新後要重算硬幣圖（`places.py mix-{slug} keep-{slug}`）與員工小人。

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
