# 朱騏簡報設計系統

做企業內訓簡報時，用來挑版型的文件。打開網頁，先看這一頁是哪一類，再數有幾個，就能找到對應的版型編號。

**網頁：<https://vizance.github.io/slide-design-system/>**

## 怎麼挑版型

1. 打開網頁，從左邊的選單選一類，例如「步驟」。不確定要選哪一類，就看「全部版型」的縮圖
2. 數一數有幾個。例如這一頁要講 5 步，就按「5 步」
3. 同一排有好幾款時，看圖片下面寫的「什麼時候用」。點圖片可以放大，看製作時要注意什麼
4. 討論簡報時直接講編號，例如「這一頁用步驟 5A」

選單分成 3 大類，讓講師判斷講述會不會太多、哪裡要加互動：

| 大類 | 什麼時候用 | 類型 |
| --- | --- | --- |
| 講述法 | 講師講，學員聽和看 | 步驟、重點、對照、關係、材料、人物、指令 |
| 互動法 | 學員自己想、自己寫、自己做，或和同學討論 | 提問、活動 |
| 開場、換段、收尾 | 讓學員知道課程走到哪裡 | 轉場 |

步驟、重點和對照要數有幾個，其他類型不用數。

已經知道編號或用途時，用最上面的搜尋框比較快，例如輸入「5 步」。用手機看時沒有左邊的選單，「全部版型」那一頁就是選單。

## 怎麼選顏色

版型都一樣，只有主色跟著課程主題換。用網頁最上面的按鈕切換。

| 課程主題 | 主色 |
| --- | --- |
| 復盤與規劃 | 綠色 |
| AI | 紫色 |
| 筆記與學習 | 藍色 |

想直接給別人看某一種顏色，在網址後面加 `?c=green`、`?c=purple` 或 `?c=blue`。

## 字要多大

標題是這一頁的結論，所以標題用 88，內文用 48，差 1.8 倍。標題一行最多 18 個字，超過就斷成兩行，不縮小字。其他字級和依據寫在網頁的「設計規則」→「字級級距」。

## 標題要放多高

標題和內容當成一整組，放在畫面中間偏上一點。看內容有多高，標題只有 3 種位置，寫在版型外層的 `class`：

| `class` | 內容高度 | 標題的框從哪裡開始 |
| --- | --- | --- |
| `page` | 高過 540px | 96px |
| `page mid` | 301 到 540px | 152px |
| `page low` | 300px 以下 | 208px |

標題兩行時用 `page two`，`mid` 改成內容 301 到 420px。四周留白和東西之間的距離，寫在網頁的「設計規則」→「版面位置」。

## 編號怎麼看

以「步驟 5A」為例：

| 部分 | 意思 |
| --- | --- |
| 步驟 | 類型，這一頁在做什麼 |
| `5` | 有 5 步。不用數的類型沒有數字，例如「指令 A」 |
| `A` | 5 步的第 1 款。第 2 款是 B |

編號後面加「進度」，是同一款只亮出現在講的那一項；加「回顧」，是講完之後全部打勾。例如「步驟 5A 進度」。

編號給了就不換。刪掉的版型，編號也不再給別人用。2027 年以前用的編號（例如 `M02.L2`）還是搜尋得到，以前存下來的網址也能用。

## 怎麼更新

跟 Claude 說想改什麼就可以，例如「重點 3B 的框再粗一點」。Claude 會改下面的檔案，再重新產生網頁：

| 檔案 | 內容 |
| --- | --- |
| `modules.json` | 大類、類型、有幾個，還有每款版型的名稱、使用時機和提醒 |
| `themes.json` | 每套配色的主題和色號 |
| `slides/<編號>.html` | 每款版型的投影片原始碼，格式是 Claude Slides 的一頁。檔名的編號不留空格，例如 `步驟5A.html` |
| `slides.css` | 投影片的樣式 |
| `img/` | 課程大綱的示範照片 |
| `site.css` | 網頁本身的樣式 |
| `site.js` | 切換右邊的內容、搜尋、放大和換顏色 |
| `build.py` | 把上面的檔案組成 `index.html` |

在這個資料夾執行：

```bash
python3 build.py
```

看到 `index.html：10 個類型、98 款版型、3 套配色` 這樣的訊息，就是產生成功。推到 `main` 之後，網頁大約幾分鐘內會更新。

不要直接改 `index.html`，下次產生時會被蓋掉。

同一個數量放 3 到 4 款。選單裡用空白隔開的每一群，也最多 4 個類型。超過 4 個時，`build.py` 會停下來提醒。

## 看到新的樣板怎麼加

看到別人的投影片排得不錯，把圖貼給 Claude，說「這個可以收進來」。Claude 會照這個順序做：

1. 判斷是哪一類，再數有幾個。例如步驟、4 個，就和「4 步」那一排的版型比
2. 只有顏色或裝飾不同時，直接用現有的版型。排法不同，才新增一款
3. 只拿排法，改成這套系統的字級、外框和配色，做好先給你看圖
4. 你同意後，放進 `slides/`、`slides.css` 和 `modules.json`，編號接在那一排的最後面

還在試的版型，在 `modules.json` 那一筆加上 `"draft": true`，網頁會標示「提案」。確定要用時拿掉這個欄位，編號照舊。

## 範例內容

版型裡的會議、人名和日期都是虛構的示範文字。

照片來自 [Unsplash](https://unsplash.com)，採 [Unsplash 授權](https://unsplash.com/license)。攝影者是 [engin akyurt](https://unsplash.com/photos/red-and-yellow-hand-tool-bPiuY2ZSlvU)、[Terrillo Walls](https://unsplash.com/photos/a-person-writing-on-a-notebook-with-a-pen-vq8vdVxFrtc)、[Mohamed Nohassi](https://unsplash.com/photos/-0xMiYQmk8g)、[Jakub Żerdzicki](https://unsplash.com/photos/someone-is-checking-items-off-a-checklist-weJ7qyjHYwk) 和 [Kat von Wood](https://unsplash.com/photos/person-raising-hand-in-a-classroom-setting-with-audience-W1HWLCLDeN4)。

圖示來自 [Lucide](https://lucide.dev)，採 [ISC 授權](https://github.com/lucide-icons/lucide/blob/main/LICENSE)。
