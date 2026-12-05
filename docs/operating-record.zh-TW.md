# 營運紀錄

> 本框架在正式環境運轉的彙總數字，計數日 2026-12-06（台北時間）。系統每天簽發新收據，數字只會往上走。收據檔案與內部政策保持私有；計數與計數方法是公開的。

## 這套框架之下在跑什麼

- 一個 AI 工具主站（[ampm-aiops.com](https://ampm-aiops.com)）與多個主題子站（money、travel、buy、pick 等），由 AI 代理在工作單／品管閘／收據的流程下建造與營運。
- 站上資料庫收錄 423 個 AI 工具（2026-12-06 計數）。
- 開放資料集：[awesome-ai-tools-pricing](https://github.com/AMPM-AIOPS-HQ/awesome-ai-tools-pricing)——每一筆都附官方來源網址與最後查核日期。
- 對外透明頁（[transparency/live](https://ampm-aiops.com/transparency/live/)）與公開的每日循環紀錄（[data/loop-status.json](https://ampm-aiops.com/data/loop-status.json)）。

## 工作收據（彙總）

| 類型 | 數量 | 說明 |
|---|---|---|
| 主工作單（`WO-*`） | 1,136 | 按月：2026-08：11／09：151／10：355／11：536／12（進行中）：83 |
| 子工作單（`SUB-WO-*`） | 298 | 主單之下派工的子單 |
| 補簽收據（`BACKFILL_*`） | 219 | 封存修復期間補簽，各註明所屬原單 |
| 作廢結案紀錄 | 59 | 取消的單也留紀錄（見生命週期文件） |

每張收據都帶票號、當時生效規則的雜湊、開工與簽發時間、驗證行。收據檔案保持私有；以上計數是它們的公開紀錄。

## 引擎實測結果

政策注入後，四個指標在政策組全部 100%、對照組全部 0%，兩顆免費檔位模型一致（每組每模型 2 跑）。分數在 [`results/`](../results/)；限制在 [`closed-loop-engine.zh-TW.md`](closed-loop-engine.zh-TW.md)。這是可重現的示範，不是統計研究。

## 誠實揭露

- 正式系統正在遷移到新的控制框架。舊排程平行續跑，作為對照組與回退路徑；遷移每一步都照一般工作開單留收據。
- `results/` 樣本小，已標明為示範。
- 收據檔案私有；上面的數字是計數，不是收據本身。

## 自己驗（約 3 分鐘）

1. 透明頁：https://ampm-aiops.com/transparency/live/
2. 每日循環紀錄：https://ampm-aiops.com/data/loop-status.json
3. 開放資料集：https://github.com/AMPM-AIOPS-HQ/awesome-ai-tools-pricing
4. 引擎自檢：`python3 engine/langgraph_lab_exp.py --selftest`——結尾 `SELFTEST=1`，零 API、零金鑰
