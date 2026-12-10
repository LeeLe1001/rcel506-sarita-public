# Sarita's Analysis: Customer Segmentation & Repeat-Visit Prediction

## Overview

This project analyzes POS transaction and card payment records for **Sarita's Authentic Mexican Restaurant** from January 2, 2025 to September 8, 2026. Because Clover POS customer profiles are missing on 36.0% of paid orders and 99.61% of profiles opted out of email/SMS marketing, this notebook recovers anonymized bank card histories to track repeat diners, segments customers using unsupervised K-Means clustering to diagnose the 2026 sales drop, and builds a supervised machine learning pipeline to predict 90-day repeat visits.

## Data Sources

1. **Clover POS Transactions & Payments (`orders.csv`, `payments.csv`, `customers.csv`):**
   - Covers **17,134 valid paid orders** ($599,559.90 total paid revenue) from January 2, 2025 to September 8, 2026.
   - Links **15,008 single-card orders** (87.6% of paid orders) to **9,572 unique anonymized bank card IDs** (`CARD_00001` - `CARD_09572`) using card brand, BIN (`first6`), `last4`, and expiration date.
   - Customer profile table (`8,269` records) confirms only **32 customers (0.39%)** have `marketingAllowed = True`.

2. **Store Schedule & Menu Catalog (`opening-hours.csv`, `categories.csv`, `items.csv`):**
   - Verifies daily **7:00 AM** opening hours so late-night orders (`00:00 - 03:59 AM`) are assigned to Dinner/Late rather than Breakfast.
   - Maps order line items (`lineItems.elements`) to **25 official food and drink categories** to measure category variety and Food + Drink/Side pairing rates per card.

## Methodology & Workflow

1. **Order Cleaning & Card Identity Recovery:**
   - Filtered raw orders to paid, non-test transactions (`> $0`), converted timestamps to Houston local time (`US/Central`), standardized dining channels (`Dine In` vs. `Not Dine In`), and excluded 42 multi-card split-bill orders (0.25%) to prevent double-counting.

2. **Retention Exploratory Data Analysis (Uniform 90-Day Windows):**
   - Evaluated 90-day 3rd-visit rates by 1st-to-2nd visit day gap, return rates by prior menu category variety (`1-2` vs. `3+` categories, stratified by visit count and recency), and 90-day return rates by first-visit daypart.

3. **Unsupervised Customer Segmentation (`K-Means, K = 4`):**
   - Log-compressed visit days, capped top 1% spend and basket-size outliers, standardized 8 card-level behavioral features (`StandardScaler`), and clustered all `9,572` cards into **4 behavioral segments** (validated via `Inertia`, `Silhouette` score, `PCA`, and Ward hierarchical clustering), then decomposed matched **Jan 2 - Aug 31** year-over-year sales across segments.

4. **Supervised 90-Day Repeat-Visit Prediction:**
   - Built two non-overlapping temporal cohorts of repeat cards (`2+` visit days): a training cohort at `2026-01-01` (`n = 1,274`) and an out-of-time test cohort at `2026-06-01` (`n = 1,777`; `11.87%` natural return rate).
   - Embedded `StandardScaler` inside `scikit-learn` `Pipeline`s with 5-fold `GridSearchCV` and compared 6 models: Most-Frequent Dummy, Recency-Only Baseline, Tuned L1 Logistic Regression, Decision Tree, Random Forest, and XGBoost.

## Key Findings

- **Early Return & Menu Pairing Lift Retention:** Diners who return within **1-7 days** are nearly twice as likely to make a 3rd visit within 90 days (**52.2%** vs. **27.0%** after `>120` days), and diners who try **3+ menu categories** or pair **Food + Drink/Side** return at consistently higher rates.
- **Primary Driver of the 2026 Sales Drop:** Across matched **Jan 2 - Aug 31** windows, total paid sales fell **-$86.8K (-31.9%)** and tracked single-card sales fell **-$57.1K (-24.3%)**. **Higher-Spend Dine-In** (`n = 1,564` cards) accounted for **60.4% (-$34.5K)** of the tracked net decline (orders fell from `941` to `508`), followed by **Lunch/Dinner Dine-In** (**-$19.1K**) and **Smaller Baskets / Low Pairing Rate** (**-$8.6K**, only **20%** drink/side pairing rate).
- **Breakfast Resilience:** **Breakfast-Focused** (`n = 1,930` cards) had the highest first-visit 90-day return rate (**22.1%**) and was the **only segment that grew in 2026 (+$5.1K / +12.3% YoY)**, indicating no morning discounting is needed.
- **90-Day Repeat-Visit Model Performance:** **Tuned L1 Logistic Regression** achieved the strongest holdout generalization (**`ROC-AUC = 0.8226`**, **`Average Precision = 0.3864`**, **`Recall = 68.72%`** capturing `145` of `211` returning cards) with zero overfitting, outperforming the Recency-Only Baseline (`AP = 0.3492`) and separating top-quintile vs. bottom-quintile return rates by **25x (`35.4%` vs. `1.4%`)**.
- **In-Store POS Receipt Trial Recommendation:** Because **99.61%** of customer profiles disallow digital marketing and return odds drop sharply once `overdue_ratio` (`days_since_last_visit / avg_gap`) rises, checkout intervention should target **`1.0x - 3.0x` overdue repeat cards** via a 50/50 POS printed receipt trial offering a 14-day Food + Drink/Side pairing coupon.

## Tools & Libraries Used

- **Environment:** Python 3 (Google Colab / Jupyter Notebook)
- **Data Processing:** `pandas`, `numpy`, `json`
- **Machine Learning & Statistics:** `scikit-learn`, `scipy`, `xgboost`
- **Visualization:** `matplotlib`
