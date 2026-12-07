# 3D 櫃體配置交接說明

這份文件供接手加工的 AI 或開發者使用。請先讀取本文件，再修改場景。

## 檔案用途

| 檔案 | 用途 |
| --- | --- |
| `index.html` | 原始基準場景，保留最初配置並標示東西南北。 |
| `editable_copy.html` | 目前主要加工版本。後續配置修改以此檔為準。 |
| `comparison.html` | 左右並排檢視 `index.html` 與 `editable_copy.html`。 |
| `cabinet_layout_3d.dxf` | 先前匯出的 3D DXF；尚未更新到目前配置，不可視為最新版。 |

`comparison.html` 使用相對路徑載入前兩個 HTML，請保留三個檔案在同一資料夾。

`index.html` 的櫃體 7 上方放了 GP8 手臂。網格 `meshes/gp8_*.json` 由 `src/gp8/stl/`（ROS-Industrial `motoman_gp8_support`，noetic-devel）經 `~/Documents/Claude_Sandbox/YASKAWA_3D/tools/stl_to_json.py` 產生，不要手改；關節原點、轉軸、軟極限以 `src/gp8/gp8_macro.xacro` 為準。網格打包成 `meshes/gp8_meshes.js`（`window.GP8_MESHES`），以一般 `<script>` 載入，所以雙擊 `file://` 開啟也看得到手臂；找不到時才退回 `fetch()` JSON。`meshes/` 要和 HTML 放在一起；JSON 重新產生後，`gp8_meshes.js` 也要跟著重新打包。

- 底座法蘭面中心在櫃體 7 頂面中央 `(0.65, 0.8, 0.6)`；零位為下臂垂直、上臂水平朝西（機器人 +X → 世界 −Z，+Y → 世界 −X 南，+Z → 世界 +Y）。
- 右上「GP8 各軸角度」面板可調 S/L/U/R/B/T（度），範圍限制在 xacro 軟極限；「全部歸零」回零位。S 正向由西轉向南。
- 可達範圍：`meshes/gp8_reach.js` 由 `tools/gp8_reach.py` 依官方軟極限（S ±170°、L −65°~+145°、U −70°~+190°）掃出 **P 點（手腕中心）** 的動作範圍，最大到達 727 mm，與型錄一致。畫面上半透明殼為側視輪廓繞 S 軸 ±170° 的 3D 範圍（後方 20° 缺口）；深藍線為型錄式側視輪廓，會跟著 S 軸轉；細線圓弧為 L 軸高度的最大到達半徑。左上「隱藏／顯示可達範圍」可切換。注意這是 P 點範圍，不含法蘭 80 mm 與夾爪長度。
- `index.html` 另有杯架（0.15 × 0.6 × 0.6 m）放在櫃體 2 上，中心 `(-0.075, 0.05)`：北緣貼齊櫃體 2 北緣（x = 0），東西方向置中。
- `editable_copy.html` 也有同一套 GP8 模型與各軸面板，底座在櫃體 7 頂面中央 `(0.525, 0.8, 0.625)`。`robotYaw.rotation.y = 0` 是朝北的零位；目前櫃體 7 預設逆時針轉 45°，手臂掛在櫃體 7 上一起轉（`robotArm.rotation.y = π/4`），所以實際**朝西北**。

## 開啟場景

Three.js 透過 CDN 載入 ES modules。直接以 `file://` 雙擊 HTML 時，瀏覽器可能阻擋模組載入。請在此資料夾開啟終端機並執行：

```bash
python3 tools/serve.py
```

`tools/serve.py` 等同 `python3 -m http.server 8000`（只聽 127.0.0.1），另外允許頁面以 `PUT /cabinet_layout.json` 寫入配置檔；用一般 `http.server` 開也能看，只是不能寫檔。

然後瀏覽：

```text
http://localhost:8000/comparison.html
```

停止時，在終端機按 `Control+C`。兩個 iframe 場景可各自旋轉、縮放。

`editable_copy.html` 以 http(s) 開啟時改用專案內的 Three.js 0.170（`vendor/three/`，只有 `build/three.module.js` 與 `examples/jsm/controls/OrbitControls.js`，MIT 授權），不需要網路；以 `file://` 開啟時仍用 CDN（瀏覽器不允許 `file://` 載入本機模組）。importmap 由 `<head>` 內一小段 script 依 `location.protocol` 產生。要用其他 addon 時，要把檔案一起放進 `vendor/three/examples/jsm/` 並加進 `sw.js` 的 `SHELL` 清單。`index.html`、`comparison.html` 仍只用 CDN。

## 雲端版（GitHub Pages）

專案放在公開 repo <https://github.com/SpookyChen/3d-layout>（`master` 分支根目錄，有 `.nojekyll`），以 GitHub Pages 發佈：

- 編輯器：<https://spookychen.github.io/3d-layout/editable_copy.html>
- 基準場景：<https://spookychen.github.io/3d-layout/>（`index.html`）、比較：`…/comparison.html`

`git push` 到 `master` 後約一分鐘自動更新（`gh api repos/SpookyChen/3d-layout/pages --jq .status` 看建置狀態）。repo 是公開的，所有檔案（配置、STL、DXF、本文件）任何人都看得到。

雲端版是靜態網站，不能寫回 `cabinet_layout.json`：頁面偵測到 `github.io`（或伺服器對 PUT 回 403/404/405/501）就不再嘗試寫檔，配置只存在該瀏覽器的 `localStorage`，狀態列提示用「匯出配置檔」備份。開啟時讀的 `cabinet_layout.json` 是 repo 裡 commit 的那份（規則同「重新開啟時載入哪一份配置」）。iPhone 用 Safari 開編輯器網址並「加入主畫面」，即可離線使用（https 下 service worker 才會啟用）。

## iPhone（網頁版 / PWA）

`editable_copy.html` 可以在 iPhone Safari 執行，也可以「加入主畫面」當成 App 開啟（全螢幕、自己的圖示）。

1. Mac 與 iPhone 連同一個 Wi‑Fi，在 Mac 上執行：

   ```bash
   python3 tools/serve.py --lan
   ```

   終端機會印出 `http://<Mac 的 IP>:8000/editable_copy.html`，用 iPhone Safari 開這個網址（第一次 macOS 防火牆可能會問是否允許 Python 接受連線）。`--lan` 讓同一網路上的任何人都能開頁面並改寫 `cabinet_layout.json`（舊檔留成 `.bak`），只在信任的網路使用；不加 `--lan` 時仍只聽 127.0.0.1。
2. Safari 分享按鈕 →「加入主畫面」。之後從主畫面圖示開啟。
3. 這樣連線時，iPhone 上的修改也會自動寫回 Mac 上的 `cabinet_layout.json`，Mac 與 iPhone 開啟時都套用較新的一份。

離線使用：`sw.js`（service worker）會快取頁面、Three.js、GP8 網格與圖示，沒有網路也能開；但 iOS 只在 **https**（或 localhost）下啟用 service worker，所以用 `--lan` 的 `http://192.168…` 開時沒有離線快取，Mac 的伺服器要開著。要離線使用，需把整個資料夾放到 https 網站（例如 GitHub Pages）後從那裡加入主畫面；在那種靜態網站上不能寫回檔案，配置只存在 iPhone 的瀏覽器，用「匯出配置檔」帶回電腦。`sw.js` 採網路優先、失敗才用快取，`cabinet_layout.json` 不快取；新增需快取的檔案時加進 `SHELL` 並改 `VERSION`。

觸控操作（`(pointer: coarse)` 時才顯示的按鈕與說明，桌面版不變）：

- 單指拖曳旋轉視角、雙指縮放平移。**先點一下選取**櫃體或設備，再拖曳它才會移動；拖曳未選取的東西只會轉視角（避免手機上誤移）。拖曳中放上第二根手指會取消這次移動並還原。點空白處取消選取。
- 「🧲 吸附」開關取代 Shift：關閉時移動與量測都不吸附。
- 旋轉、上一步、量測都用面板按鈕（R、⌘Z、M、Esc 的替代）。
- 「匯出配置檔」在 iPhone 上開啟分享選單（儲存到「檔案」、AirDrop），「載入配置檔」可從「檔案」選 JSON。
- 窄螢幕（≤ 600 px）時，「GP8 各軸角度」與「配置編輯」兩個下方面板一次只展開一個；預設視角與「俯視配置」會拉遠，讓整個房間塞進直式畫面，俯視時置中在上下面板之間的空間。面板位置避開瀏海與底部橫條（`env(safe-area-inset-*)`）。

PWA 相關檔案：`manifest.webmanifest`（名稱「櫃體配置」、`start_url` 為 `editable_copy.html`）、`icons/icon-180.png`（iOS 主畫面圖示）、`icon-192.png`、`icon-512.png`、`sw.js`。`tools/serve.py` 會以 `application/manifest+json` 送出 manifest，`sw.js` 送 `Cache-Control: no-cache`。

## 座標與方向

- 場景使用公尺；尺寸清單顯示公分。
- Three.js 的 `x` 是畫面左右軸，`z` 是圖面上下軸，`y` 是垂直高度。
- 依使用者指定的俯視方位：`+x = 北`、`-x = 南`、`-z = 西`、`+z = 東`。
- 俯視畫面因此為：右北、左南、上西、下東。
- 俯視按鈕使用 `camera.up = (0, 0, -1)` 來維持上述方向；重設視角時會恢復一般相機 up 向量。
- 從俯視方向看，順時針旋轉使用 `rotation.y = -Math.PI / 2`；逆時針使用 `Math.PI / 2`。
- 櫃體的 `w`、`d` 分別是初始幾何在 x、z 軸的尺寸；旋轉後請按旋轉角度重新推算地面外框。

## 目前 `editable_copy.html` 的櫃體配置

櫃體皆為高 0.8 m。以下 `(x,z)` 是底面中心，單位公尺；標示 `CW` 代表俯視順時針 90°。

| 櫃體 | 原始底面尺寸 | 中心 `(x,z)` | 旋轉 / 備註 |
| --- | ---: | ---: | --- |
| 1 | 1.8 × 0.6 m | `(0.85, -2.825)` | CW 90°；不使用，放在西牆外（因此會顯示「超出矮牆內側」紅色警告）。 |
| 2 | 0.6 × 0.9 m | `(-0.20, 0.45)` | 南側取杯台。 |
| 3 | 0.6 × 1.2 m | `(0.375, -0.30)` | CW 90°；西緣貼西牆內側。 |
| 4 | 0.9 × 0.9 m | `(1.60, 0.325)` | 與櫃體 5 上下相接。 |
| 5 | 0.9 × 0.6 m | `(1.60, 1.075)` | |
| 6 | 0.6 × 0.75 m | `(0.775, 1.55)` | CW 90°；東側，東緣貼走道。 |
| 7 | 0.3 × 0.3 m | `(0.525, 0.625)` | 順時針 315°（＝逆時針 45°，`rotation: π/4`，每次 15°）；GP8 底座，手臂隨之**朝西北**（`robotArm.rotation.y = π/4`）。 |

目前預設值（櫃體與設備）取自使用者的 `solution3.json`（savedAt 2026-12-03T08:45:37Z），`cabinet_layout.json` 內容與其相同。程式中 `DEFAULTS_SAVED_AT` 記錄這個時間：瀏覽器或檔案裡存的配置若不比它新就忽略，所以直接開啟頁面一定先顯示這組預設。後續加工時請以此表及 `editable_copy.html` 中 `cabinets` 陣列為準。

## 目前設備配置（`editable_copy.html`）

設備以獨立 `THREE.Group` 建立；設備組的 y 座標是櫃體頂面高度 0.8 m，幾何本體在組內以半高位置放置。

| 設備 | 尺寸（寬 × 深 × 高） | 中心 `(x,z)` | 目前位置 / 顏色 |
| --- | ---: | ---: | --- |
| 冰淇淋機 | 0.3 × 0.8 × 0.8 m | `(0.00, -0.20)` | 櫃體 3 上；不旋轉；淡藍色。 |
| 落杯機 | 0.9 × 0.4 × 0.5 m | `(1.60, 1.175)` | 櫃體 5 上；珊瑚色。 |
| 製冰機 | 0.6 × 0.55 × 0.88 m | `(0.775, 1.575)` | 櫃體 6 上；180°；淡綠色。 |
| 咖啡機 | 0.4 × 0.6 × 0.7 m | `(1.45, 0.675)` | 櫃體 4 上；CW 90°；咖啡色系。 |
| 封膜機 | 0.3 × 0.5 × 0.6 m | `(1.40, 0.225)` | 櫃體 4 上；CW 90°；淡紫色。 |
| 杯蓋機 | 0.65 × 0.45 × 0.8 m | `(0.70, -0.275)` | 櫃體 3 上；CW 90°；黃色。 |
| 杯架 | 0.15 × 0.6 × 0.6 m | `(-0.35, 0.60)` | 櫃體 2 上；180°；取杯點，箭頭朝北；淺木色。 |

杯架是**取杯點**：手臂從箭頭那面放杯，使用者從對面取杯。取杯一律從南面，所以杯架應貼齊南緣、箭頭朝北。

每台設備四個側面都有自己的名字（由 `equipment` 清單的 `name` 產生，依各面寬度縮放、放在上半部），取代原本只在正面的小標籤；改名只要改 `name`。

設備尺寸的欄位次序以目前模型定義為 x 寬、z 深、y 高。旋轉後請以世界座標的實際包圍盒檢查位置和間距。

## 矮牆（`editable_copy.html`，固定不可移動）

- 實際環境：西、北、東三面是牆；南面的矮牆只是示意範圍，之後可能視情況加牆。使用者（取杯的人）只從南面接觸。

- 由 `WALL` 常數定義：內尺寸南北 3.40 m（x，即東、西牆長）× 東西 2.95 m（z，即南、北牆長），高 0.20 m，牆厚 0.10 m（在內尺寸線外側）。
- 南牆內側貼齊櫃體 1、2 南緣（x = −0.55），西牆內側貼齊櫃體 1、3 西緣（z = −0.60）；牆內側 x −0.55～2.85、z −0.60～2.35，中心 `(1.15, 0.875)`。
- 南牆（x = −0.55）開 0.85 m 缺口，貼齊東側內角：z 1.50～2.35（其中 z 1.50～2.10 在櫃體 2 南側，實際淨開口 25 cm）。改 `gapFromEast` 可讓缺口離東內角一段距離。
- 缺口地面畫有門開啟範圍：半徑 0.85 m 的 1/4 圓（橘色半透明＋圓弧線＋開啟位置的門扇線）。由 `WALL.door` 設定：目前 `hinge: 'east'`（鉸鏈在東側門框 z 2.35）、`swing: 'in'`（向北、往牆內開，門扇貼在牆內側面 x −0.55，範圍 x −0.55～0.30、z 1.50～2.35）。注意：此範圍與櫃體 1 西南角（x 0～0.30、z 1.50～2.10）重疊，目前配置下門無法全開。`swing: 'out'` 為向南往牆外開。
- 走道：L 形 0.50 m 寬地面範圍（綠色半透明、虛線外框、箭頭表示行走方向），寬度由 `WALL.walkWidth` 設定，各段在 `WALL.walks`。東側段從南牆缺口沿東牆內側到北牆：x −0.55～2.85、z 1.85～2.35，箭頭朝北。北側段沿北牆內側從東側段到西牆：x 2.35～2.85、z −0.60～1.85，箭頭朝西。櫃體或設備的佔地與任一段重疊時會變紅，並警告「佔用走道」。目前預設配置中，櫃體 1（z 1.5～2.1）、冰淇淋機、製冰機、杯架都伸入東側段 0.25～0.35 m；北側段目前淨空（櫃體 4、5 北緣在 x 2.10）。
- 牆設 `noPick`，不能選取或拖曳。拖曳櫃體時，櫃體會吸附到牆的內側面；櫃體超出牆內側時會變紅並警告。

## `editable_copy.html` 的配置編輯（瀏覽器內）

左下「配置編輯」面板與場景互動：

- 點選櫃體或設備即選取（點到設備選設備，點到手臂選櫃體 7）；拖曳移動，中心以 2.5 cm 為單位，並在 4 cm 內吸附邊緣（櫃體吸附櫃體；設備吸附櫃體與其他設備）；按住 Shift 拖曳不吸附。點空白處或按 Esc 取消選取。
- 「↶ 上一步」或 ⌘Z／Ctrl+Z 回到前一個步驟：每次移動、旋轉、載入配置檔、還原預設之前，都會先記下整個配置（最多 50 步），按一次退一步，按鈕上顯示還能退幾步。紀錄只存在這次開啟的頁面裡，重新整理後清空；回到上一步後的配置照常自動儲存。
- 「↻ 順時針 90°」或 R 鍵、「↺ 逆時針 90°」或 Shift+R 以櫃體中心旋轉。櫃體 7（GP8 底座）每次轉 15°（`cabinets` 項目的 `rotStep: 15`），選取它時按鈕會顯示 15°；非 90° 倍數的角度在配置檔中以小數 `turns` 加上 `angle`（度，順時針）記錄，載入時優先讀 `angle`。斜放時的重疊／吸附／牆內檢查以旋轉後的外接矩形計算。
- 設備（`equipment` 清單：冰淇淋機、落杯機、製冰機、咖啡機、封膜機、杯蓋機、杯架）在櫃頂平面 y = 0.8 m 移動，放開後以 `attach()` 掛到中心底下的櫃體，之後會跟著該櫃體移動、旋轉；中心不在任何櫃體上時標紅警告。GP8 手臂固定掛在櫃體 7。新增設備時要加進 `equipment` 清單並填 `w`/`d`。
- 每台設備頂面有箭頭，代表應面向機械手臂的那一面；預設指向貼標籤那面（模型本地 +Z），`equipment` 清單的 `front` 可相對設備另轉（俯視順時針 90° 次數）：杯蓋機 `front: -1`（CCW 90°）、落杯機與杯架 `front: 1`（CW 90°）。箭頭隨設備旋轉。該面是四個側面中最朝向 GP8 底座的一面時箭頭為綠色，否則為橘色，選取時面板顯示「正面（箭頭）未朝向手臂」（只是提示，不會讓邊線變紅）。要換成別的面，旋轉設備即可（轉 180° 佔地不變）。
- 「📏 量測」或 M 鍵進入量測模式（游標變十字、取消選取，按鈕呈按下狀態）：在場景上點兩個點，畫出紅色連線與距離標籤，面板顯示距離（cm）以及南北、東西、高差分量與水平距離；第三次點擊重新開始。點到的是櫃體、設備、地面或牆的表面，4 cm 內自動吸附到方塊的角點（按住 Shift 點擊則不吸附）；手臂可達範圍、半透明面、箭頭與名字標籤不會被點到。點擊後拖曳仍是旋轉視角。再按一次 M、按鈕或 Esc 離開。量測不會改動或儲存配置。
- 櫃體與櫃體、設備與設備重疊時邊線變紅，面板顯示警告（不檢查設備與櫃體邊緣的突出）。
- 每次變更自動存到 `localStorage`（鍵 `cabinet-layout:editable_copy:v1`）；用 `tools/serve.py` 開啟時，同時寫入同資料夾的 `cabinet_layout.json`（前一版留成 `cabinet_layout.json.bak`，已列入 `.gitignore`）。開啟頁面時比較兩者的 `savedAt`，套用較新的一份；所以換瀏覽器也會拿到檔案裡的配置。`file://` 或一般 `http.server` 開啟時無法寫檔，面板狀態列會註明。「匯出配置檔」/「載入配置檔」仍可手動搬移。「還原預設」清除瀏覽器儲存，並把 `cabinet_layout.json` 改寫成程式碼中的預設值。
- 配置檔格式（v2）：`{ version: 2, cabinets: { "櫃體 1": { x, z, turns } ... }, equipment: { "咖啡機": { x, z, turns } ... } }`，`x`/`z` 為底面中心世界座標（公尺），`turns` 為俯視順時針 90° 次數（`rotation.y = -turns × 90°`）。套用時先擺櫃體再擺設備；v1 檔（只有 cabinets）仍可載入，設備會跟著櫃體走。
- 配置檔的櫃體項目可加 `hidden: true`，表示這個櫃體不使用（隱藏，不參與重疊／吸附／選取）；隱藏狀態也會被自動儲存。「還原預設」會恢復顯示。
- 建議配置：`layout_proposal_C.json`（最新）——以「南面取杯」和手臂可達範圍為前提：杯架貼齊南緣放在南側櫃體 2 上（x −0.55～−0.40，箭頭朝北），手臂（櫃體 7）移到 `(0.20, 0.60)` 緊鄰取杯台，到杯架 0.60 m；其他設備在手臂西、北、東三側，正面全部朝向手臂，距離 0.55～0.65 m；櫃體 1 不放設備，放在北側空地 `(2.00, 0.30)` CW 90° 當備品櫃（不用 hidden，舊版頁面載入也不會重疊）。已通過重疊、牆內、走道、門開範圍檢查。`layout_proposal_A.json` 為早期版本，僅供參考。用「載入配置檔」套用。
- 上面兩張表是**程式碼預設值**；瀏覽器內存的配置會覆蓋它們。要把某次編輯結果定為新預設，請把匯出的數值寫回 `cabinets` 陣列並更新表格。

## 重新開啟時載入哪一份配置（`editable_copy.html`）

是否讀寫 `cabinet_layout.json` 取決於開啟方式：

| 開啟方式 | 讀 `cabinet_layout.json` | 寫回 `cabinet_layout.json` |
| --- | --- | --- |
| `python3 tools/serve.py` → `http://localhost:8000/editable_copy.html` | 會 | 會（每次移動／旋轉自動寫回） |
| 一般 `python3 -m http.server` | 會 | 不會 |
| 雙擊用 `file://` 開啟 | 不會（瀏覽器不准網頁讀本機檔） | 不會 |

開啟頁面時依下列順序決定顯示哪一份：

1. 讀取此瀏覽器的 `localStorage` 存檔，以及 `cabinet_layout.json`（僅限 http 開啟）。
2. `savedAt` 不晚於 `DEFAULTS_SAVED_AT`（目前為 `solution3.json` 的 2026-12-03T08:45:37Z）的一律忽略。
3. 剩下的兩份中，套用 `savedAt` 較新的一份。
4. 都沒有時，顯示程式碼中的預設值（`cabinets` 陣列與各設備的 `position` / `rotation`，目前即 `solution3.json` 的內容）。

因此目前 `cabinet_layout.json`（與 `solution3.json` 相同、`savedAt` 相同）開啟時會被忽略，畫面直接是程式碼預設值，兩者內容一樣。之後用 `tools/serve.py` 開啟並編輯，新配置寫入 `cabinet_layout.json`、時間較新，下次開啟就會載入它。要讓每次開啟都以 `cabinet_layout.json` 為準，請用 `tools/serve.py` 開啟。`localStorage` 依網址來源分開（`file://`、`http://localhost:8000`、不同瀏覽器各自一份）。

要把某份配置設成新的預設值：把數值寫進程式碼預設值，並把 `DEFAULTS_SAVED_AT` 改成該檔的 `savedAt`（舊存檔才會被忽略），同時更新上方表格。

## 修改注意事項

1. 一般配置修改只改 `editable_copy.html`；除非使用者要求，保留 `index.html` 作為基準版本。
2. 兩個 HTML 都有東西南北地面標示；`comparison.html` 左側載入基準，右側載入副本。
3. 若改了位置、尺寸、顯示狀態或朝向，同步更新右側資訊面板，以免標示過時。
4. 隱藏設備可設 `group.visible = false`；櫃體可在 `cabinets` 項目使用 `visible: false`，建構組時會套用。
5. 目前 DXF 與 ZIP 是較早版本，尚未同步最新修改。若要交付 CAD 檔，應從最新 `editable_copy.html` 的幾何重新匯出。
6. 使用者以中文描述方向；請沿用本文件的方位定義，不要假設畫面右側必為東。
