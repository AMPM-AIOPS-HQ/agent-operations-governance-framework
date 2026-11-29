# Minimal dry-run demo

<p><b>English</b> · <a href="#zh-tw">繁體中文 ↓</a></p>

A small local demo of a work order, four gates and a receipt. It needs only Python 3.9 or newer. It needs no server, no keys and no network.

> [!IMPORTANT]
> This is a teaching demo. A `success` receipt here is **not** a production approval or a compliance certification.

## Ground rules the demo enforces

1. **Do not report what did not happen.** A run that was not executed is `pending`, never `success`.
2. **Keep the evidence.** Every receipt records the start and end time, the work-order hash, the exact command and the exit code.
3. **No evidence means `unknown`.** Missing proof is never guessed or filled in.
4. **A failure keeps its original error.** The raw error stays in the receipt, and a failed run is never replaced by a successful-looking copy.
5. **The agent's own word is not evidence.** The status comes from checks that ran, not from what the agent says it did.

## Run it

```bash
git clone https://github.com/AMPM-AIOPS-HQ/agent-operations-governance-framework.git
cd agent-operations-governance-framework
python3 scripts/validate_demo.py --work-order examples/work-order.dry-run.yaml
cat examples/receipt.success.json
```

The last line of the third command should be `RESULT status=success exit_code=0 expected_status=success`.

## The three cases

| Case | Command | Exit code | Receipt |
|---|---|:--:|---|
| Success | `python3 scripts/validate_demo.py --work-order examples/work-order.dry-run.yaml` | 0 | [`receipt.success.json`](../examples/receipt.success.json) |
| Failure | `python3 scripts/validate_demo.py --work-order tests/fixtures/work-order.scope-conflict.yaml` | 1 | [`receipt.failure.json`](../examples/receipt.failure.json) |
| Unknown | `python3 scripts/validate_demo.py --work-order examples/work-order.dry-run.yaml --input examples/no-such-input.txt` | 3 | [`receipt.unknown.json`](../examples/receipt.unknown.json) |

- **Failure**: the work order lists one action as both allowed and prohibited. The scope gate stops it, and the receipt keeps the original error in `raw_error`.
- **Unknown**: the demo input is missing, so there is no evidence. The receipt says `unknown`. It does not say `success`.

## The four gates

1. **Format**: all 12 work-order fields are present and the work order has not expired. Missing fields stop the run with exit code 2.
2. **Scope**: every planned action is allowed, no prohibited action is triggered, and the receipt is written only inside `examples/` or `demo-output/`.
3. **Status**: the status comes from what actually happened. If there is no evidence, the status is `unknown`.
4. **Evidence**: `success` needs exit code 0 and no error. `failure` must keep the original error.

## Statuses

| Status | Meaning |
|---|---|
| `success` | Ran, and the evidence shows it passed |
| `failure` | Ran, and the evidence shows it failed or hit an error |
| `unknown` | Not enough evidence yet. Nothing is guessed or filled in |
| `pending` | Not run yet. Do not call it done |
| `revoked` | Approval was withdrawn. Do not continue |
| `cancelled` | A person stopped it. It is never rewritten as success or failure |

The demo run produces the first three. The receipt check (`--check-receipt`) knows the rules for all six.

## Check a receipt

```bash
python3 scripts/validate_demo.py --check-receipt examples/receipt.failure.json
```

## Run the tests

```bash
python3 -m unittest discover -s tests
```

The tests re-run the three cases at a fixed time and compare the results with the three receipt files in `examples/`.

## Next: a guard

The receipt is written after the run. [guard-demo.md](guard-demo.md) adds checks that run before an action and before anyone says "done".

## Limitations

- The work order in `examples/` expires at `2026-12-31T23:59:59Z`. After that, the success case fails at the format gate. This is the gate working as designed. Change `expiry` to try it again.
- The YAML reader understands only the simple `key: value` and `- item` lines used in the examples.
- Exit code 3 for `unknown` is a choice made by this demo.

---

<a id="zh-tw"></a>

# 最小乾跑示範

一個在自己電腦上跑的小示範：工作單 → 四道閘門 → 收據。只需要 Python 3.9 以上，不用主機、不用金鑰、不連網路。

> [!IMPORTANT]
> 這只是教學示範。這裡的 `success` 收據**不是**生產核准，也不是合規認證。

## 示範守住的基本原則

1. **沒發生的事不能說有發生。** 沒執行的就是 `pending`，不能寫成 `success`。
2. **要留證據。** 每張收據都記下開始與結束時間、工作單雜湊、實際執行的指令、退出碼。
3. **沒有證據就是 `unknown`。** 缺的證據不猜、不補寫。
4. **失敗要保留原始錯誤。** 原始錯誤留在收據裡，失敗的結果不能被一份看起來成功的版本蓋掉。
5. **Agent 自己說的不算證據。** 狀態由實際跑過的檢查決定，不是看 Agent 說它做了什麼。

## 跑起來

```bash
git clone https://github.com/AMPM-AIOPS-HQ/agent-operations-governance-framework.git
cd agent-operations-governance-framework
python3 scripts/validate_demo.py --work-order examples/work-order.dry-run.yaml
cat examples/receipt.success.json
```

第三行跑完，最後一行應該是 `RESULT status=success exit_code=0 expected_status=success`。

## 三個案例

| 案例 | 指令 | 退出碼 | 收據 |
|---|---|:--:|---|
| 成功 | `python3 scripts/validate_demo.py --work-order examples/work-order.dry-run.yaml` | 0 | [`receipt.success.json`](../examples/receipt.success.json) |
| 失敗 | `python3 scripts/validate_demo.py --work-order tests/fixtures/work-order.scope-conflict.yaml` | 1 | [`receipt.failure.json`](../examples/receipt.failure.json) |
| 未知 | `python3 scripts/validate_demo.py --work-order examples/work-order.dry-run.yaml --input examples/no-such-input.txt` | 3 | [`receipt.unknown.json`](../examples/receipt.unknown.json) |

- **失敗**：這張工作單把同一個動作同時寫在允許和禁止裡。範圍檢查會擋下來，收據的 `raw_error` 會保留原始錯誤。
- **未知**：示範輸入檔不存在，拿不到證據。收據寫 `unknown`，不會寫成 `success`。

## 四道閘門

1. **格式**：工作單 12 個欄位都要有，而且還沒過期。缺欄位就停下來，退出碼 2。
2. **範圍**：每個要做的動作都在允許清單裡，沒有碰到禁止動作，收據只寫在 `examples/` 或 `demo-output/`。
3. **狀態**：狀態依實際結果決定。沒有證據就是 `unknown`。
4. **證據**：`success` 必須退出碼 0 而且沒有錯誤；`failure` 必須保留原始錯誤。

## 狀態

| 狀態 | 意思 |
|---|---|
| `success` | 執行過，證據顯示通過 |
| `failure` | 執行過，證據顯示沒通過或出錯 |
| `unknown` | 證據還不夠，不猜、不補寫 |
| `pending` | 還沒執行，不能說完成 |
| `revoked` | 核准已撤銷，不能繼續 |
| `cancelled` | 有人明確叫停，不能改寫成成功或失敗 |

示範執行會產生前三種；收據檢查（`--check-receipt`）六種的規則都會檢查。

## 檢查一張收據

```bash
python3 scripts/validate_demo.py --check-receipt examples/receipt.failure.json
```

## 跑測試

```bash
python3 -m unittest discover -s tests
```

測試會用固定時間重跑三個案例，再跟 `examples/` 裡的三個收據檔比對。

## 下一步：守衛

收據是跑完之後才寫的。[guard-demo.md](guard-demo.md#zh-tw) 加上動作之前、說「完成了」之前的檢查。

## 限制

- `examples/` 裡的工作單 `2026-12-31T23:59:59Z` 到期。過了這個時間，成功案例會在格式檢查失敗，這是閘門照設計在運作。想再試，改 `expiry` 就好。
- YAML 讀取只認範例裡用到的 `key: value` 和 `- item` 兩種寫法。
- `unknown` 用退出碼 3，是這個示範自己定的。
