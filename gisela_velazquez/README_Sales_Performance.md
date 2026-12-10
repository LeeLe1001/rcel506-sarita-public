# Saritas Sales Performance Analysis

**Notebook:** `Saritas_Sales_Performance.ipynb`

A Google Colab notebook that checks the quality of the Clover POS exports for a local Mexican restaurant and measures how sales changed between 2025 and 2026. It is the first step of the Saritas analysis. The item-level and profitability work is in `saritas_analysis.ipynb` (see `README_Menu_Engineering.md`).

## What it does
1. **Loads six Clover exports** from Google Drive: employees, shifts, payments, orders, categories and items.
2. **Runs a data-quality report** on each table: data types, missing values, % missing and unique values. It also counts duplicate rows (none were found in any table).
3. **Plots missing-value heatmaps** for the orders and payments tables.
4. **Plots trends:** daily revenue (from payments), daily transaction counts and monthly average ticket.
5. **Computes yearly KPIs:** revenue, orders and average ticket, with % change from 2025 to 2026.
6. **Compares Jan–Sep of each year** with month-by-month charts of revenue, average ticket and order count.

## Results saved in the notebook
| Metric | Value |
|---|---|
| Total sales (all data) | $599,523.93 |
| Total orders | 17,145 |
| Average ticket | $34.97 |
| 2025 (full year) | $407,482.21 · 11,473 orders · $35.52 avg ticket |
| 2026 (partial year) | $192,041.72 · 5,672 orders · $33.86 avg ticket |
| Jan–Sep 2025 vs. Jan–Sep 2026 | revenue **-38.25%**, orders **-35.15%**, avg ticket **-4.78%** |

The decline comes mostly from fewer orders. The average ticket fell much less.

## Inputs
Google Drive folder `.../Dataset Saritas/csv/` containing:
```
csv/
├── people/employees.csv
├── operations/shifts.csv
├── transactions/payments.csv
├── transactions/orders.csv
├── inventory/categories.csv
└── inventory/items.csv
```
Update the `url1`–`url6` paths in the third code cell if your folder is elsewhere.

Clover notes: timestamps are in milliseconds, and money fields are in cents (divide by 100). The data starts in early January 2025, and 2026 is a partial year.

## Known limitations
- **The Jan–Sep window is not date-matched.** It filters `month <= 9` for both years. 2026 data appears to end around Sep 8, while 2025 includes all of September. This likely overstates the drop. The menu-engineering notebook uses a true Jan 1 – Sep 8 window.
- **Orders are not filtered to `paymentState == 'PAID'`**, so revenue may include unpaid or open orders.
- **Timestamps are converted as UTC**, not local time (America/Chicago).
- **Some cells are duplicated.** The yearly summary appears twice, and several monthly charts are near-copies. They can be consolidated.
- Totals here will not exactly match the menu-engineering notebook, which uses paid, non-refunded line items.

## Requirements
Google Colab with access to the Drive folder. Packages: `pandas`, `matplotlib`, `seaborn` (all pre-installed in Colab).

## How to run
1. Upload the notebook to Colab.
2. Use **Runtime → Run all** and approve the Google Drive mount prompt.
3. Read the KPI tables and charts in the output cells.
