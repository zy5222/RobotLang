# RobotLang

RobotLang 是一個用指令控制機器人走地圖、畫圖的迷你程式語言，以 Python 和 [PLY](https://github.com/dabeaz/ply) 實作。程式可以直接執行，也可以編譯成獨立的 Python 檔。

本專案為編譯器課程的 Final Project。

## 功能

- 變數、算術、`PRINT`、迴圈與條件判斷
- 機器人移動、轉向，以及偵測前方和終點
- 抬筆、落筆，可在地圖上畫圖
- 在終端機逐步播放動畫
- 編譯成不需要 PLY 的 Python 程式
- 執行前檢查區塊與語法，錯誤訊息附行號

## 安裝

需要 Python 3 和 PLY：

```
py -m pip install ply
```

本文的指令以 Windows 的 `py` 為例，macOS / Linux 請改用 `python3`。

## 快速開始

`auto.robo` 會讓機器人自己走到終點：

```
ROBOT
WHILE NOT AT_GOAL
    IF FRONT_CLEAR THEN
        FORWARD
    ELSE
        TURN RIGHT
    ENDIF
ENDWHILE
ENDROBOT
```

搭配地圖 `maze1.txt` 執行：

```
py main.py auto.robo maze1.txt
```

輸出：

```
S * * *
# # # *
. . . v
Goal reached! 6 steps
```

## 使用方式

```
py main.py <程式檔> <地圖檔> [選項]
```

| 選項 | 說明 |
|---|---|
| `--animate` | 逐步播放動畫 |
| `--delay=秒數` | 調整動畫速度，搭配 `--animate` 使用，例如 `--delay=0.8` |
| `--compile` | 編譯成 Python 檔 |

### 編譯

```
py main.py auto.robo maze1.txt --compile
py auto_compiled.py
```

第一行會產生 `auto_compiled.py`，執行結果與直接執行相同。編譯後的檔案不需要 PLY，也可以加上 `--animate`。

## 語法

程式必須以 `ROBOT` 開頭、`ENDROBOT` 結尾。

| 類別 | 語法 | 說明 |
|---|---|---|
| 變數 | `LET x = 5` | 宣告變數 |
| | `SET x = x + 1` | 修改變數 |
| 輸出 | `PRINT x` | 印出值 |
| 迴圈 | `FOR i FROM 1 TO 5 … ENDFOR` | 計數迴圈 |
| | `WHILE 條件 … ENDWHILE` | 條件迴圈 |
| 條件 | `IF 條件 THEN … ELSE … ENDIF` | 條件判斷 |
| 移動 | `FORWARD`、`FORWARD n` | 前進 1 格或 n 格 |
| | `TURN LEFT`、`TURN RIGHT` | 左轉、右轉 |
| 畫筆 | `PENUP` | 抬筆，移動時不留痕跡 |
| | `PENDOWN` | 落筆，目前所在的格子也會留下痕跡 |
| 偵測 | `FRONT_CLEAR` | 前方是否可以通行 |
| | `AT_GOAL` | 是否在終點 |
| 邏輯 | `NOT` | 否定條件 |
| 註解 | `//` | 單行註解 |

## 地圖格式

地圖是純文字檔，格子之間以空格分隔：

```
S . . .
# # # .
. . . G
```

| 符號 | 意義 |
|---|---|
| `S` | 起點，必須剛好一個 |
| `G` | 終點 |
| `#` | 牆 |
| `.` | 空地 |

輸出畫面中，`*` 是走過的痕跡，`>` `v` `<` `^` 是機器人的位置與面向。

## 執行規則

- 機器人一開始面向東邊（右邊）。
- 前進一格、轉向一次、抬筆或落筆各算 1 步。
- 撞牆時機器人停在原地，程式報錯並結束。
- 為了防止無限迴圈，機器人最多走 1000 步，程式最多執行 10 萬個敘述。

## 錯誤訊息

區塊沒有關閉（`noend.robo`），執行前就會擋下：

```
Line 4: 少了 ENDWHILE（第 2 行的 WHILE 還沒關起來）
```

執行時撞牆（`bump.robo`），會先畫出機器人停下的位置，再顯示原因：

```
v . . .
# # # .
. . . G
Line 3: 機器人撞到牆了
```

## 範例

| 檔案 | 內容 |
|---|---|
| `manual.robo` | 變數、算術、`PRINT`、`FOR` |
| `auto.robo` | 用 `WHILE`、`IF` 和 `FRONT_CLEAR` 自動走到終點 |
| `rhr.robo` | 右手法則走迷宮，搭配 `maze2.txt` |
| `year.robo` | 用畫筆畫出 2027，搭配 `year_map.txt` |
| `pen1.robo` | 抬筆與落筆 |
| `bump.robo` | 撞牆 |
| `short.robo` | 沒有走到終點 |
| `noend.robo` | 缺少 `END` |
| `syn.robo` | 語法錯誤 |
| `bad1.txt`、`bad2.txt` | 地圖格式錯誤 |

`py main.py year.robo year_map.txt` 的輸出：

```
S * * . * * * . * * * . * * *
. . * . * . * . . . * . . . *
* * * . * . * . * * * . . . *
* . . . * . * . * . . . . . *
* * * . * * * . * * * . . . v
Goal reached! 77 steps
```

## 專案架構

```
程式檔 → checker → lexer → parser → AST ─┬→ interpreter ⇄ world → 畫面
                                          └→ codegen → xxx_compiled.py
```

| 檔案 | 作用 |
|---|---|
| `main.py` | 程式進入點，串起所有步驟 |
| `checker.py` | 檢查 `ROBOT` / `FOR` / `WHILE` / `IF` 是否有對應的 `END` |
| `lexer.py` | 將程式切成 Token，定義關鍵字 |
| `parser.py` | 依 BNF 檢查文法並建立語法樹 |
| `interpreter.py` | 直接執行語法樹 |
| `world.py` | 管理地圖、機器人位置、畫筆與畫面 |
| `codegen.py` | 將語法樹翻譯成 Python |

開發時可以用 `test_lexer.py`、`test_parser.py`、`test_checker.py` 分別查看 Token、語法樹和區塊檢查的輸出。

## 已知限制

- 不支援負號，`SET x = -5` 會報語法錯誤，請改寫成 `SET x = 0 - 5`。
- 不支援函式、陣列和使用者輸入。
- 編譯後的程式遇到型別錯誤（例如字串加數字）時，會顯示 Python 原本的英文訊息。
- 動畫以 `cls` / `clear` 清除畫面，效果可能因終端機而異。
