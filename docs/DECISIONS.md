# agent-cortex 現行決策

最後修訂：2026-11-05

本檔只保留仍影響本 fork 維護與實作的取捨。操作步驟見 [`DEVELOPMENT.md`](DEVELOPMENT.md)，來源與同步方法見 [`FORK.md`](FORK.md)，版本歷史見 [`CHANGELOG.md`](../CHANGELOG.md)。

## 1. 追蹤 upstream（非 GitHub fork）

- `origin` 指向 `SanHsien/agent-cortex`，`upstream` 指向 `hamanpaul/paulsha-cortex`。
- GitHub API 回傳 `fork=false`（fork 網路關係已脫離）；本 repo 透過 `upstream` remote 與 release tag 追蹤上游。
- 不改產品名稱、不重寫歷史；保留低成本追蹤 upstream 的能力。
- 初始評估水位為 upstream `b868760`／v0.1.4。最新已評估水位與逐 release 決策見 [`UPSTREAM.md`](UPSTREAM.md)。

## 2. 定位為 research/development fork

- 值得投資的核心是 artifact-backed state transition、exact Candidate verification、independent review 與 completion authority，不是增加 agent 數量。
- 在公開高嚴重度 issues、授權與平台邊界收斂前，不把 CI success、agent 自報或 PR 存在視為 production readiness。
- 若本 fork 修正通用缺陷，優先整理為可回饋 upstream 的小型 PR；個人工作流偏好留在 fork 文件或薄包裝層。

## 3. 原生 Windows 是本 fork 的第一級環境

- PowerShell、repo-local `.venv`、native manager/monitor、Windows Startup service backend 與 Windows CI 是權威開發路徑。
- POSIX `fcntl`、directory fsync、Unix socket、process signal 與 mode semantics 均有顯式 platform adapter，不在 import/collection 階段假設 Linux。
- `.gitattributes` 仍強制 LF，保護跨平台 evidence hash 與保留的 Bash/systemd 相容檔案。
- Linux/systemd 保持支援；bubblewrap foreign-review sandbox 明確列為 Linux-only，不偽裝成 Windows 已具備的隔離保證。

## 4. 不替 upstream 擅自決定授權

- 評估水位沒有 LICENSE；本 fork 不新增一張看似涵蓋 upstream 程式碼的授權檔。
- GitHub 內 fork、研究與修正不延伸解讀成任意再散布權。在 upstream 補授權或取得作者明確同意前，不對外發佈衍生 wheel／sdist。
- 新增貢獻與安全政策只描述協作方式，不更改既有程式碼的著作權狀態。

## 5. 驗證仍由 repo 契約決定

- `tools/dev_check.ps1`／`tools/dev_check.sh` 是一致入口，不取代 `AGENTS.md` 的 changelog、PR-context policy check 與 Candidate evidence 規則。
- 每次只接受同一 Candidate 的一次權威 full gate；失敗後只重跑受影響的 focused test，再做一次完整收尾。
- WSL `/mnt/c` 的慢速不是測試失敗；但 timeout 或 skipped checks 必須如實記錄，不能包裝成通過。

## 6. Issue #442 採 ship-phase executor auth canary

- `cg` 維持 zero-tool，只能用於 read-only planning／review；Windows 由 typed-argv Python wrapper 經 stdin 傳 prompt，不退回 Bash wrapper。
- `provider:executor` 只先啟用於 `openspec-archive`／`policy-commit`。在 GitHub side effect 前檢查登入態、可用時依既有 identity 順序 reroute，全部不可用才進 `needs_human`。
- 不自動從 `gh` keyring 抽取 Copilot token，也不把 token 寫入 repository。只有 deployment runtime env 已安全提供 `COPILOT_GITHUB_TOKEN`／`GH_TOKEN`／`GITHUB_TOKEN` 時才使用；自動 secret-store 整合需另案具備 rotation、ACL、redaction 與 restart 證據。

## 2026-08-29：上游檢查補上 PR 與 issue 兩個面向

**決定**：`tools/check_upstream_updates.py` 補上以 `--state all` 收集上游 PR／issue 的邏輯，
`.github/workflows/upstream-check.yml` 補 `GH_TOKEN: ${{ github.token }}`，新增 `tests/test_upstream_updates.py`。
Baseline 既有的水位不動。

**理由**：`docs/UPSTREAM.md` 早就寫著「四個面向都要看」，`tools/upstream_baseline.json` 也記著
`reviewed_pr_through` 與 `reviewed_issue_through`——但**沒有任何程式讀那兩個欄位**，檢查器只比對
commit 水位。那兩個面向不是「查過沒發現」，是根本沒查，而每週的排程報告長得跟查過一樣綠。
這是艦隊層級的問題：24 個 fork 裡 21 個都這樣（`SanHsien/repo-fleet-ops` 的 `docs/INCIDENTS.md` <!-- doc-drift-ignore -->
第十條）。參考實作是 `SanHsien/harness-guard`。

三個性質，缺一不可：

- **`--state all`**：只查 `open` 看不到「開了又關、沒有合併」的 PR，而那正是「上游拒收、但可能對
  本 fork 有價值」的一類——已合併的遲早會經由 commit 抵達，被關掉的永遠不會。
- **`gh` 失敗時回 `None` 不回 `[]`**，報告寫 `Not checked` 並 **fail closed**（exit 2）。
  「沒查到」和「沒有」在綠色報告裡長得一樣，只有一個是真的。
- **`GH_TOKEN`**：`gh` 在 Actions 裡沒有憑證就列舉不到，配上 fail closed 會讓紅燈的意思變成
  「檢查器壞了」而不是「上游有東西」。

**證據**：落地後實跑 `python tools/check_upstream_updates.py`，三個面向都印出水位與待辦數；
本 repo 的 gate 全綠。

**已知代價**：水位以上真的有東西時，每週的 upstream-check 會回 exit 1。那是它該做的事——先前的
綠燈不是「沒有待辦」，是沒有人看。

**觸發條件**：報告列出項目時逐筆讀 diff、把採用／略過理由寫進本檔，然後才推進 baseline 的水位。

**本 repo 額外一點**：這裡追蹤的是 release tag，兩個 release 之間 commit 軸本來就是空的——
而那正是「open PR 或 issue 是上游動態唯一可見處」的時候。所以 ticket 收集放在 release 判斷
**之外**，不能只在有新 tag 時才跑，否則那幾個月照樣看不見。


## 2026-08-30：上游 #788–#816 與 #799–#815 的判定（commit 水位不推進）

PR 水位 787 → 816；issue 水位 781 → 815。**commit 水位維持 `dc8a968`（v0.1.8）**——上游已發
v0.1.10，兩版之間 **358 個 commit** 尚未逐筆審，推進等於宣稱審過。

### 結論：這 17 個 PR 全部經由 release 軸抵達，不需要在 PR 軸另行決定

本 fork 的追蹤單位是 **release tag**（`track: release`）。17 筆裡：

- **12 筆已 merged**（`#788`／`#794`–`#798`／`#801`／`#804`／`#806`／`#809`／`#811`／`#816`）——
  依定義會進 `main`、隨下一個 release tag 抵達。
- **5 筆 CLOSED 未合併**（`#789`–`#793`）。這是本來最需要小心的一類（未合併就關閉的永遠不會經由
  commit 軸抵達），所以逐筆用它們 `Closes` 的 issue 編號回查 `upstream/main`：

| PR | Closes | 在 `upstream/main` 的落地 |
| --- | --- | --- |
| `#791` | `#716` | `4200012`（builder-workspace-write 改發 `-s danger-full-access`）、`0e91ed6`（出口網路管制） |
| `#792` | `#763` | `da32375`（recover-repair-commit gate ledger 缺席時 fail-closed） |
| `#793` | `#692` | `e22ef78`（HOME lstat traceback 洩漏）、`ad3f832`（downgraded job HOME fail closed） |
| `#789` | `#681` | commit 訊息查不到編號，但 **issue #681 狀態是 CLOSED / COMPLETED** |
| `#790` | `#695` | 同上，**issue #695 CLOSED / COMPLETED** |

也就是說這 5 筆是**改用別的 PR 重新落地**後被關掉的，不是被上游拒收——內容已經在 `main` 裡，
落在那 358 個 commit 的範圍內。這正是 `PLAYBOOK` 判準三講的 squash／re-land 假象：
`ahead` 不等於「有未合併的東西」，要用主旨或 issue 編號回查。

### issue 面向：12 筆都是上游自己的缺陷回報，修正走同一條 release 軸

`#799`–`#815` 全是上游 coordinator／porcelain／trust-root 的缺陷單（builder 卡零產出、
install service 整檔取代共享設定、verifier 在唯讀 sandbox 跑不綠、agy fallback 的 terminal
不可採信…）。本 fork **確實有** `paulsha_cortex/coordinator/`（47 檔）與 `porcelain/`（13 檔），
所以這些缺陷本線多半也有；但它們是**回報**不是修正，對應的修正落在 `main`、隨 release 抵達。
在 PR/issue 軸重複決定一次沒有意義，也會與 release 審查的結論分岔。

（`trust_root/` 本 fork 沒有，那一批 issue 對本線不適用。）

### 下一步

真正的工作是 **v0.1.8 → v0.1.10 的 358 個 commit 審查**，那是一次獨立的 release 同步，
不是這一輪 ticket triage 的範圍。在那之前每週的 upstream-check 會是紅的——紅燈的意思是
「有一個 release 還沒有人讀」，不是故障。

## 2026-09-01：release-boundary defer

僅檢視 coordinator/CI 入口三筆；其餘 401 commits 含 release/deployment/policy contract，故不採用、
不推進 `dc8a968`。下一切片為 v0.1.9 tag 的 bounded diff，需通過 dev check 與 release qualification。

## 2026-10-01：v0.1.8 → v0.1.11 release 審查

**決定**：以 release 邊界與目錄分區審查 v0.1.9／v0.1.10／v0.1.11（1189 commit），baseline 推進到 v0.1.11
（`989199f`），PR 水位 1250、issue 水位 1237。只採用 `_yaml.py` subset parser 修正；coordinator／monitor／
porcelain 契約整批列為「待採用」，release／trust_root／qualification 判為不適用。

**理由**：coordinator 一組檔案與本 fork 的 Windows 改動大量重疊且彼此相依，無法逐支挑選；整批併入需要
獨立分支與完整測試套件，不是這一輪的範圍。推進 baseline 的意思是「這個 release 已被讀過並分類」，
不是「已全部併入」。

**觸發條件**：在獨立分支做完整 release sync，並以完整測試套件驗證。逐項判定見 [`UPSTREAM.md`](UPSTREAM.md) 同日條目。

## 2026-10-26：觀察清單（上游原有程式的缺陷，fork 不改）

深度掃描在 `paulsha_cortex/_yaml.py` 的 subset parser 找到下列缺陷。程式是上游原有（上游 tip 相同），依 fork 規則不在此修，觸發條件＝上游修正落地，或 fork 實際讀到受影響的 frontmatter。

- **單引號純量被當 Python 字面值**：`x: 'C:\new\temp'` 解成含換行與 tab 的字串（YAML 單引號內反斜線是字面字元）；`x: 'it''s'` 解成 `its`（應為 `it's`）；`x: "a" "b"` 靜默解成 `ab`（應報錯）。
- **非 ASCII 數字**：`x: ²` 通過 `str.isdigit()` 後 `int()` 丟出 `ValueError`，不是呼叫端捕捉的 `YAMLError`。
- **行內註解不剝除**：`x: a # c` 解成 `a # c`。
- **巢狀行內清單**：`x: [a, [b, c]]` 丟 `YAMLError`（明確失敗，非靜默）。

## 2026-10-31：依政策停用 `agy` executor

**決定**：從 packaged default registry（`paulsha_cortex/coordinator/data/model-identities.yaml`）中移除 `executor: agy`（`gemini-3.1-pro-high`）候選身分，不再列入內建 roster。預設 planning 身分改由其他 independence domain（`claude`/`sonnet`，domain: `anthropic`）承接。保留 `build_agy_argv` 與 `SubprocessLauncher("agy")` 程式實作以便向後相容或未來自訂 overlay 使用，但不排入內建候選身分。`cortex doctor` 同步改為只要求 registry 內至少有一個 planning 身分（不再硬性要求 agy），`--probe-live` 只有在 registry 含 agy 身分（host overlay 明示宣告）時才執行 `agy` 探測，否則回報 `agy: pass / disabled by policy`。

**理由**：維護者 2026-10-27 政策：第三方 agent 不得經 `agy --print` 等方式使用 Antigravity 個人訂閱；內建 roster 原先將 agy 排在第一順位做 planning／review，會使自動化排程與 coordinator 在缺乏顯式覆寫時直接嘗試叫用 `agy`。移除該身分後，coordinator 與 workflow run 在使用內建 registry 時不會再主動挑選 `agy`，planning 與 review 依序由 `anthropic`（`claude`）、`openai`（`codex`）等具備相應能力的合格身分承接。

**觸發條件（恢復條件）**：如同 `ROADMAP.md`「刻意不做」列「恢復經 `agy` CLI 使用 Antigravity 個人訂閱的派工管道」所定：改用 `GEMINI_API_KEY` 或 Vertex 的正式 API 計費路徑，且 launcher 不再經個人訂閱 CLI，才重新考慮引入 Google / Gemini 獨立領域的 planning/review 身分。

## 2026-11-05：pytest 下限維持相容性政策

**決定**：test 與 dev extras 的 `pytest>=9.1` 保持不變，兩處宣告行加入 `freshness-hold`。這是常態相容性下限，不是釘版；安裝仍可選用 9.2.0 或更新版本。

**理由**：本次 PyPI 現行版為 9.2.0，沒有已識別的測試需求要求提高至 9.2。宣告下限是相容性承諾，不以新版發佈作為提高下限的理由。已檢視 [pytest 9.2.0 release notes](https://docs.pytest.org/en/stable/changelog.html#pytest-9-2-0-2026-10-27)，本次不修改測試行為或宣稱完成最低版本矩陣驗證。

**重新評估條件**：測試開始依賴較新版 API、必要修正，或支援的 Python／pytest 相容性政策改變時，同步檢視兩個 extras 的下限與 hold。

## 2026-12-26：CI 只在 Windows 跑

維護者只使用 Windows（2026-12-22 決定不維護 macOS 與 Linux）。測試與安裝煙霧測試只在 Windows 跑 Python 3.13（實測 3.10 在 Windows 有 39 項失敗：`os.fchmod` 到 3.13 才支援 Windows，所以在 Windows 用本 repo 要 3.13）；打包留在 Linux runner。同步上游時不要帶回 Linux 測試矩陣。

**重審條件**：要在 Linux 或 macOS 上實際使用時。
