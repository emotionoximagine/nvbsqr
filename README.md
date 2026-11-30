> 📈 **free trading signals — daily picks** — [subscribe here](https://194-242-56-10.sslip.io/m/gh)

# Can Machine Learning Tell Which Breakouts Will Follow Through?

*The Turtle breakout signal on 18 ETFs, 2010-2026*

**David Sheylar** · September 2026 · [Report (PDF)](report/report.pdf) · [Full results](research/results/README.md)

---

**Why I did this.** I built and run an automated trading bot based on the Turtle rules. Before trusting it—or trying to improve it with machine learning—I wanted to know whether its signal would hold up under a test designed to catch it failing. This repository is that test, including the parts that did not work out.

A 20-day breakout—buying when a market closes at its highest level in 20 trading days—is the entry signal of the classic Turtle trading system. This study asks two questions about it: can machine learning distinguish the breakouts that will follow through from those that will fail, using only what is known at the signal close; and does the complete Turtle system earn a return beyond luck? Before any modelling, the backtest the work started from was audited and corrected. Every model, threshold and rule was then fixed and committed **before** the data it was judged on was used, and the final test set was used once.

## Results

| Question | Test | Result |
|---|---|---|
| Can a model filter breakouts? | An SVM chosen in advance, trained on 2010-2021, scored once on the untouched breakouts of 2022 to mid-2026 | **AUC 0.515** against a pre-registered bar of 0.54: **not passed** |
| Does the full Turtle system have an edge? | Textbook System 1 with pyramiding, stops, shorts and next-open fills, rules fixed in advance, 2022 to mid-2026, 10 bps per fill | **Sharpe −0.45**, 95% interval [−1.20, +0.26]: **no demonstrated edge**, against +0.67 for holding the same 18 ETFs |

<p align="center"><img src="research/results/figures/holdout.png" width="880" alt="The SVM's AUC through every stage, and holdout AUC per year"></p>

Five models, from logistic regression to a neural network, learned patterns in 2010-2017 that did not hold afterwards. The strongest model, chosen by a rule stated in advance, fell from 0.736 on its training years to 0.545 on validation and 0.515 on the holdout, within noise of a coin flip. On this neutral universe, breakouts win about as often as entering on a random day, and the full system roughly broke even before costs and lost money after them. Both are negative results, reported as they came out.

## How bias was kept out

- **An audit first.** The original backtest had off-by-one entry and exit channels, filled trades at a price only known after the close, ignored dividends, and had its ticker list chosen by its own backtest profit. Each finding is documented, and the measurable ones have a proof script ([audit](research/results/audit_and_fixes.md)).
- **A neutral universe.** 18 ETFs, one per market, chosen by liquidity rules committed before any result ([rules](research/docs/UNIVERSE.md)).
- **A control group.** Every breakout statistic is compared with the same rules applied to every day, and with the coin-flip rate.
- **No look-ahead.** Features stop at the signal close, entries fill at the next open, prices are adjusted for splits and dividends, and 90-day purges separate the design, validation and holdout periods.
- **Pre-registration.** Each decision was committed before the result it governs existed. Commit times are preserved in this repository's history:

| Decision fixed | Commit | Time |
|---|---|---|
| Research universe and its rules | [`be52536`](../../commit/be5253660c15318d4c7e62e2ea61f70523c08f98) | 2026-09-22 18:36 |
| Signal, label, control group, one trade at a time | [`4ffbd23`](../../commit/4ffbd233d20f3db5fea0d50c80cd40d38bc3c110) | 2026-09-22 20:54 |
| Features | [`9b7cc15`](../../commit/9b7cc15ee77f532688c75b81e8e24aec65acf46b) | 2026-09-23 09:58 |
| Holdout moved to its own file | [`317388d`](../../commit/317388d797e6ab77713e40b58f46bd2610677494) | 2026-09-23 12:21 |
| Model list, settings and the bar | [`464cfd1`](../../commit/464cfd1f5220c92dbd5529d5c098c12d0e35ee7e) | 2026-09-23 13:20 |
| Holdout test plan | [`54ebe09`](../../commit/54ebe09f6f9a4d059cec6819186e50ce6bfa8d58) | 2026-09-23 14:14 |
| Holdout test script, before its single run at 16:26 | [`ccbaf24`](../../commit/ccbaf24557c8d45443f50ba71d9b25cb4e15d355) | 2026-09-23 15:04 |
| Full-system rules, costs, control group and reading | [`ec43f4d`](../../commit/ec43f4d6476a18f08273ac5598489e1b4ce93a8d) | 2026-09-23 18:06 |

The study was carried out in a larger private repository and published here with its history intact: the same commits, messages and timestamps, limited to the `research/` folder. Commit ids quoted inside the detailed pages refer to that original repository.

## Read more

| | |
|---|---|
| [Report (PDF)](report/report.pdf) | The study as a short paper: question, method, results, limitations |
| [Full results](research/results/README.md) | Every result with its figures, and links to the detailed pages |
| [Holdout test](research/results/holdout.md) | The final test, written by the test script in its single run |
| [Full Turtle system](research/results/system.md) | The complete system, cost levels, leverage and the 2010-2021 context |
| [Pre-registration documents](research/docs/) | The plan (`SPEC.md`), audit log (`AUDIT.md`), universe rules (`UNIVERSE.md`), full-system rules (`PHASE3.md`) |

## Repository layout

| Folder | Contents |
|---|---|
| `research/src/` | The study, in order: `01` labels and control group, `02` features, `03` models and walk-forward, `04` the holdout test, `05` the full system; plus data download, statistics and figures |
| `research/experiments/` | Proof scripts for the audit findings |
| `research/results/` | The results pages and `figures/` |
| `research/docs/` | The pre-registration documents |
| `report/` | The report, as Markdown and PDF |

## Reproduce

```bash
pip install -r requirements.txt
python3 research/src/fetch_history.py SPY IWM EFA EEM IYR TLT IEF LQD HYG UUP FXE FXY GLD SLV USO UNG DBA DBB
python3 research/src/01_count_breakouts.py      # labels and control group
python3 research/src/02_features.py             # features; the holdout goes into its own file
python3 research/src/03_model.py                # five models, walk-forward
python3 research/src/04_holdout.py              # the final test (in the study it was run once)
python3 research/src/05_system.py               # the full Turtle system, all cost levels
python3 research/src/report_figures.py          # figures
```

Prices come from Yahoo Finance, which can revise its history, so a rerun on newly downloaded data may differ slightly. All models use a fixed random seed.

## License and contact

Code under the [MIT License](LICENSE). To cite this study, see [CITATION.cff](CITATION.cff).

David Sheylar · david.sheylar@gmail.com


---

**📡 free trading signals — daily picks** → https://194-242-56-10.sslip.io/m/gh
