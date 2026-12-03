3D_Layout 使用說明

內容：
- comparison.html：左右並排比較目前配置與可調整副本
- index.html：目前配置
- editable_copy.html：獨立副本，後續調整可改這份
- cabinet_layout_3d.dxf：3D CAD 中介檔，可在 CAD 軟體中另存為 DWG

開啟比較頁：
Three.js 使用 ES modules，請勿直接雙擊 comparison.html 以 file:// 開啟，部分瀏覽器會因本機來源限制而阻擋模組載入。

macOS 開啟方式：
1. 將本資料夾放入 ~/Desktop/3D_Layout。
2. 開啟「終端機」，輸入：
   cd ~/Desktop/3D_Layout
   python3 -m http.server 8000
3. 在瀏覽器開啟 http://localhost:8000/comparison.html
4. 使用完畢後，在終端機按 Control+C 停止伺服器。

比較頁左右場景各自獨立，可分別旋轉及縮放。
