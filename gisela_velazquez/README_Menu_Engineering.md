# Saritas Menu Engineering & Profitability Analysis

**Notebook:** `saritas_analysis.ipynb`

A Google Colab notebook that analyzes item-level Clover POS data for a local Mexican restaurant. It finds which menu items drive revenue and profit, which ones hurt margins, and what to promote, reprice or prune. For the high-level sales overview, see `README_Sales_Performance.md`.

## Pipeline
| Section | What happens |
|---|---|
| **0. Setup** | Imports, configuration constants, shared helper functions |
| **1. Load & parse POS data** | Reads `orders.csv`, parses the JSON `lineItems.elements` column, and computes the true item price (base price plus modifiers, excluding Clover's "+" surcharge). Refunded and non-revenue lines are dropped. |
| **2. Clean item names** | Normalizes text (accents, punctuation), fixes POS abbreviations and typos, removes filler words, and applies a hand-built alias map. This turns roughly 1,000 raw names into about 870 clean items. |
| **3. Product families & matched window** | Groups variants into product families, such as breakfast tacos, mini tacos and aguas frescas. Builds a Jan 1 – Sep 8 window so 2025 and 2026 are comparable. Adds day/night shift (cutoff 3 PM), daypart and day-of-week. |
| **4. Product performance** | Core-item tables (at least 20 units sold) with revenue share, order penetration and YoY change. Also performance quadrants, high-ticket "sleepers", and shift, daypart and day-of-week summaries. |
| **5. Recipe costs & gross profit** | Reads `costs_new.xlsx` (all sheets, header row auto-detected) and matches recipes to POS items. Gross profit, food-cost % and margin come out by product family, shift and year. |
| **6. Dashboards** | Two 4-panel dashboards: product performance and profitability. |
| **7. ML menu engineering** | Gaussian Mixture Model clustering of food entrees (k=4) and beverages/sides (k=3), using 7 features: volume, unit margin, food cost %, penetration, night share, basket pull and YoY momentum. Each cluster gets an archetype and a recommended action. |
| **8. Repricing & callouts** | Elasticity-based repricing simulator, plus a MILP that picks the 6 best menu "callout box" items under food-cost and archetype constraints. |
| **9. Market basket analysis** | Item pair counts and association rules (support, confidence, lift). |
| **10. Downloads** | Triggers browser downloads of all outputs. |

## Inputs
- Google Drive folder (path set in `BASE` at the top of the notebook). Only `transactions/orders.csv` is required.
- The recipe-cost workbook `costs_new.xlsx` is downloaded automatically with `gdown` using `COSTS_FILE_ID`. Its sheets need columns named `Menu Item` and `Cost of Menu Item`.

## Outputs
| File | Contents |
|---|---|
| `GMM_Menu_Engineering_2025_2026.xlsx` | Cluster summaries, all food and beverage items with archetype and recommended action, and a priority action list |
| `Saritas_Market_Basket_Analysis.xlsx` | Top pairs, all association rules, and high-confidence upsell pairings |
| `product_performance_dashboard.png` | Top families, YoY movers, menu matrix, shift comparison |
| `final_profitability_dashboard.png` | Gross profit vs. COGS, shift profit, top profit drivers, food-cost watchlist |
| `ml_unsupervised_gmm_menu_engineering.png` | GMM archetype scatter plots |
| `menu_redesign_action_chart.png` | Repricing and callout-box profit lift |
| `menu_costed_line_items.parquet`, `menu_engineering_features.csv` | Intermediate tables for reuse in other notebooks |

## Configuration (top of the notebook)
| Constant | Meaning |
|---|---|
| `BASE` | Drive folder holding the CSVs |
| `COSTS_FILE_ID` | Google Drive ID of the recipe-cost workbook |
| `WINDOW_END` | Month/day that ends the matched window (`(9, 8)`) |
| `SHIFT_CUTOFF_HOUR` | Hour separating day and night shift (`15`) |
| `MIN_CORE_UNITS` | Minimum units for a "core" item (`20`) |
| `CALDO_POLLO_YIELD`, `CALDO_RES_YIELD` | Bowls per batch, used to turn batch cost into per-bowl cost |
| `MBA_ITEM_COL` | Column used for basket analysis (`product_family`) |

**Update `WINDOW_END` when new 2026 data arrives.**

## Known limitations
- **Cost coverage is partial.** Items without a recipe or an explicit cost mapping are left out of gross-profit figures. The notebook prints the coverage % and the top unmatched items. Check these before quoting margins.
- **Some costs are assumptions:** canned soda ($0.65), iced tea ($0.35), caldo batch yields, and portion splits for mini and individual tacos.
- **Price elasticities are assumed, not estimated.** They are set per archetype (-0.45 to -1.35). The repricing results are scenarios, not forecasts.
- **"Annual" profit lifts use only the Jan 1 – Sep 8 window**, so they cover about 8 months of data, not a full year.
- **Cluster labels are tied to cluster ids.** The archetype names (`C0`, `C1` and so on) are mapped by hand. If the data or filters change, check them against the cluster profile table.
- **The notebook has not been run end-to-end yet.** It was refactored from an earlier version, so compare its key tables against your previous results on the first run.

## Requirements
- Google Colab, with Google Drive access to the data folder
- Python packages (pre-installed in Colab unless noted): `pandas`, `numpy`, `matplotlib`, `scikit-learn`, `scipy` (1.9 or later, for `milp`), `openpyxl`, `pyarrow`, `gdown` (usually present)

## How to run
1. Upload the notebook to Colab and adjust the configuration block.
2. Use **Runtime → Run all** and approve the Google Drive mount prompt.
3. Download the generated Excel and PNG files from the final cell.

## Data notes
- Source: Clover POS exports. Timestamps are in milliseconds, and money fields are in cents (divide by 100).
- The data starts in early January 2025, and 2026 is a partial year.
