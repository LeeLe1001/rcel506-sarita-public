# RCEL 506 Final Project - Sarita's Authentic Mexican Restaurant (Public Repository)

**Team Members:** Le Li · Toavina Andriamanalina · Gisela Velazquez  
**Client:** Sarita's Authentic Mexican Restaurant (Pasadena, TX)  
**Data Window:** Clover POS exports (January 2, 2025 - September 8, 2026)  
**Live Interactive App (Streamlit):** https://rcel506-sarita.streamlit.app/

> [!IMPORTANT]
> **Quick Access Links:**
> - **Live Interactive Streamlit App:** 👉 **https://rcel506-sarita.streamlit.app/**
> - **Full Repository & Complete Dataset (Including Raw POS Files):** 👉 **https://drive.google.com/file/d/1LYVJFa45BEd0qNQ23YQe9nJKirP2en5E/view?usp=sharing**
>
> To protect the restaurant's business confidentiality and customer/employee privacy, sensitive local POS data (such as payment/card records, customer PII, employee/shift credentials, merchant banking/gateway settings, and raw order dumps) are **not uploaded** to this public GitHub repository. All complete project files and the entire raw dataset archive can be accessed via the Google Drive link above.

---

## Data Privacy & What Is Included Here

- **Included in this public repository:**
  - All analytical Jupyter notebooks (with rendered charts, metrics, and anonymized tables; raw POS row previews redacted in `notebooks/RCEL506 Project - Sarita's Problem.ipynb`)
  - All team module READMEs, OWLET evaluation documents, final presentation decks, and project logs
  - Fully runnable integrated Streamlit Checkout Simulator (`streamlit_app/`) and Market Basket app (`toavina_andriamanalina/app.py`) backed by anonymized/pre-aggregated datasets (`streamlit_app/data/`, `streamlit_app/data_processed/`, `toavina_andriamanalina/cleaned_transactions.csv`)
  - Non-sensitive menu catalog, store opening hours, order types, and cleaned item-level tables under `csv/`
- **Excluded from this public repository (available in the Google Drive archive above):**
  - `csv/transactions/payments.csv`, `payments.xlsx` (bank card metadata & payment details)
  - `csv/transactions/orders.csv`, `orders.xlsx`, `orders_cleaned_header.csv`, `tenders.csv`, `csv/raw_archive/` (raw POS order payloads with embedded payment/customer/employee metadata)
  - `csv/people/customers.csv`, `employees.csv` (customer & employee PII / POS PINs)
  - `csv/operations/shifts.csv`, `printers.csv`, `csv/inventory/tags.csv` (employee/owner shift credentials & local network device identifiers)
  - `csv/merchant/merchant*.csv`, `properties.csv`, `gateway.csv`, `address.csv` (merchant banking, gateway, and account identifiers)

If you want to re-run the raw POS ingestion cells from scratch, download the complete archive from the Google Drive link above (`https://drive.google.com/file/d/1LYVJFa45BEd0qNQ23YQe9nJKirP2en5E/view?usp=sharing`).

---

## Repository Structure (Organized by Team Member)

| Team Member | Analytical Focus | Main Files & Documentation |
| :--- | :--- | :--- |
| **Le Li** | Customer Segmentation (`K-Means`), Retention EDA, & 90-Day Repeat-Visit Classification (`Tuned L1 Logistic Regression` vs. Baselines) | - Notebook: [`notebooks/RCEL506 Project - Sarita's Problem.ipynb`](notebooks/RCEL506%20Project%20-%20Sarita's%20Problem.ipynb)<br>- Module README: [`le_li/README.md`](le_li/README.md)<br>- OWLET Evaluation: [`le_li/OWLET_Evaluation_Le_Li.docx`](le_li/OWLET_Evaluation_Le_Li.docx) |
| **Toavina Andriamanalina** | POS Item Standardization (`RapidFuzz`) & Market Basket Analysis (`Apriori` Association Rules) | - Notebook: [`toavina_andriamanalina/Market_Basket_Analysis_jupiter_notebook.ipynb`](toavina_andriamanalina/Market_Basket_Analysis_jupiter_notebook.ipynb)<br>- Module README: [`toavina_andriamanalina/README.md`](toavina_andriamanalina/README.md)<br>- Interactive App: [`toavina_andriamanalina/app.py`](toavina_andriamanalina/app.py)<br>- Cleaned Baskets: [`toavina_andriamanalina/cleaned_transactions.csv`](toavina_andriamanalina/cleaned_transactions.csv)<br>- OWLET Evaluation: [`toavina_andriamanalina/OWLET_Evaluation_Toavina.pdf`](toavina_andriamanalina/OWLET_Evaluation_Toavina.pdf) |
| **Gisela Velazquez** | Sales Performance Diagnostics, Recipe Unit Costs, `GMM` Menu Engineering, & Repricing/Callout Optimization | - Sales Diagnostics Notebook: [`gisela_velazquez/Saritas_Sales_Performance.ipynb`](gisela_velazquez/Saritas_Sales_Performance.ipynb)<br>- Sales README: [`gisela_velazquez/README_Sales_Performance.md`](gisela_velazquez/README_Sales_Performance.md)<br>- Menu Engineering Notebook: [`gisela_velazquez/saritas_analysis.ipynb`](gisela_velazquez/saritas_analysis.ipynb)<br>- Menu Engineering README: [`gisela_velazquez/README_Menu_Engineering.md`](gisela_velazquez/README_Menu_Engineering.md)<br>- OWLET Evaluation: [`gisela_velazquez/OWLET_Evaluation_Gisela.pdf`](gisela_velazquez/OWLET_Evaluation_Gisela.pdf) |
| **Team Integrated App** | Closed-Loop Checkout Simulator (Retention Score + Basket Pairing + Recipe Margin Check) | - Live App: https://rcel506-sarita.streamlit.app/<br>- App Code: [`streamlit_app/app.py`](streamlit_app/app.py)<br>- App Data: `streamlit_app/data/` & `streamlit_app/data_processed/` |
| **Final Presentation** | Team Final Presentation Deck (8-Minute Story + Code Audit Backup) | - Slides: [`documents/Saritas_Final_Presentation.pptx`](documents/Saritas_Final_Presentation.pptx) |

---

## How the Three Modules Connect

1. **Who & When (`Le Li`):** Matched Jan 2 - Aug 31 paid sales fell **-$86.8K (-31.9%)**, with **99.61%** of customer profiles opting out of email/SMS. `K-Means` (`K = 4`) shows **Higher-Spend Dine-In** drove **60.4% (-$34.5K)** of the tracked-card decline while **Breakfast-Focused** grew **+12.3%**. Out-of-time **Tuned L1 Logistic Regression** (`ROC-AUC = 0.8226`, `AP = 0.3864`) beats both Naive Dummy (`0.1187`) and Recency-Only (`0.3492`) baselines and confirms Food + Drink/Side pairing positively predicts 90-day return.
2. **What to Offer (`Toavina Andriamanalina`):** Standardized `17,021` order baskets via `RapidFuzz` and ran `Apriori` (`min_support = 50/17,021`, `min_confidence = 0.30`), identifying **`Orden de Trompo -> Agua de Sabor`** (`689` co-orders, `53.3%` confidence, `3.34x` lift) as the #1 actionable Lunch/Dinner pairing.
3. **Profitability & Menu Economics (`Gisela Velazquez`):** Paired modifier-recovered POS prices with `117` recipe unit costs (`costs_new.xlsx`) and `GMM` menu clustering, showing house **Aguas Frescas** cost only **~$0.39** to make (`~90%` gross margin) and can safely fund a **14-day checkout-receipt pairing offer** (`+$8.01` net gross profit even on a free-drink return coupon).

---

## Requirements

See [`requirements.txt`](requirements.txt) for shared Python packages (`pandas`, `numpy`, `matplotlib`, `scipy`, `scikit-learn`, `xgboost`, `joblib`, `mlxtend`, `streamlit`, `plotly`).
