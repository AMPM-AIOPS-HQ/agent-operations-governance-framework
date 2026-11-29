# Generic guard example

<p><b>English</b> · <a href="#zh-tw">繁體中文 ↓</a></p>

A rule written in a document only works if someone reads it. A guard is a small program that checks every time, before anything happens. This example shows three guard habits that most teams can use:

1. **Check before acting.** The agent asks before it acts. Only actions the work order allows get through. Everything else is blocked, including actions nobody thought to list (default deny).
2. **No "done" without a receipt.** The agent can say the work is done only when there is a `success` receipt for the current work order. `unknown`, `failure`, a missing receipt or a receipt for an older work order is blocked.
3. **Log every decision.** Each ALLOW or BLOCK is written as one line to `demo-output/guard-log.jsonl`, with the time, what was checked and why.

It needs only Python 3.9 or newer. It uses no network and runs no other programs. It is a teaching example, not a security product.

## Try it

Run these from the repository folder (see [minimal-demo.md](minimal-demo.md) for the clone step):

```bash
python3 scripts/guard_demo.py --action "讀取示範輸入"
python3 scripts/guard_demo.py --action "連線外部服務"
python3 scripts/guard_demo.py --claim-done --receipt examples/receipt.unknown.json
cat demo-output/guard-log.jsonl
```

| Command | Result | Why |
|---|---|---|
| `--action "讀取示範輸入"` | ALLOW, exit 0 | Listed in `allowed_actions` |
| `--action "連線外部服務"` | BLOCK, exit 1 | Listed in `prohibited_actions` |
| `--action "刪除資料庫"` | BLOCK, exit 1 | Not listed anywhere, so default deny |
| `--claim-done --receipt examples/receipt.success.json` | ALLOW, exit 0 | Success receipt for this work order |
| `--claim-done --receipt examples/receipt.unknown.json` | BLOCK, exit 1 | Status is `unknown`, not `success` |

The guard also blocks everything when the work order is missing, incomplete or expired.

## How to use the idea

Put the same two checks wherever your agent acts: before a tool call runs, and before a "finished" message is sent. Keep the guard's code and its allow list where the agent cannot change them. Read the log when something goes wrong.

## Limitations

- The log shows what happened. It does not stop anyone from editing or deleting it.
- The guard only knows the actions written in the work order. If the list is wrong, its decisions are wrong too.
- The demo work order expires at `2026-12-31T23:59:59Z`. After that every check is blocked, as designed.

---

<a id="zh-tw"></a>

# 通用守衛範例

規則寫在文件裡，要有人去讀才有用。守衛是一支小程式，每次動作之前都會自己檢查。這個範例示範三個大多數團隊都用得到的守衛做法：

1. **動作前先檢查。** Agent 動手前先問守衛。只有工作單允許的動作才放行，其他一律擋下，連沒人想到要列出來的動作也擋（預設拒絕）。
2. **沒有收據不能說完成。** 要有這張工作單的 `success` 收據，Agent 才能說做完了。收據是 `unknown`、`failure`、沒有收據，或收據是舊版工作單的，都擋下。
3. **每次判定都留紀錄。** 每一次放行或擋下，都寫一行到 `demo-output/guard-log.jsonl`，記下時間、檢查了什麼、為什麼。

只需要 Python 3.9 以上，不連網路，也不執行其他程式。這是教學範例，不是資安產品。

## 試試看

在倉庫資料夾裡執行（下載步驟見 [minimal-demo.md](minimal-demo.md#zh-tw)）：

```bash
python3 scripts/guard_demo.py --action "讀取示範輸入"
python3 scripts/guard_demo.py --action "連線外部服務"
python3 scripts/guard_demo.py --claim-done --receipt examples/receipt.unknown.json
cat demo-output/guard-log.jsonl
```

| 指令 | 結果 | 原因 |
|---|---|---|
| `--action "讀取示範輸入"` | 放行，退出碼 0 | 在 `allowed_actions` 裡 |
| `--action "連線外部服務"` | 擋下，退出碼 1 | 在 `prohibited_actions` 裡 |
| `--action "刪除資料庫"` | 擋下，退出碼 1 | 哪裡都沒列，預設拒絕 |
| `--claim-done --receipt examples/receipt.success.json` | 放行，退出碼 0 | 有這張工作單的成功收據 |
| `--claim-done --receipt examples/receipt.unknown.json` | 擋下，退出碼 1 | 收據是 `unknown`，不是 `success` |

工作單不存在、缺欄位或過期時，守衛一律擋下。

## 怎麼用在自己的流程

在 Agent 會動手的地方放同樣兩道檢查：工具執行前一道，送出「完成了」訊息前一道。守衛的程式和允許清單要放在 Agent 改不到的地方。出問題時去讀紀錄。

## 限制

- 紀錄只記下發生了什麼，不能防止有人去改或刪。
- 守衛只認工作單上寫的動作，清單寫錯，判定也會錯。
- 示範工作單 `2026-12-31T23:59:59Z` 到期，過了之後所有檢查都會擋下，這是照設計在運作。
