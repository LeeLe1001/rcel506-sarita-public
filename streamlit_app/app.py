import os
import ast
import datetime
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules

# 1. Basic page setup
st.set_page_config(page_title="Sarita's Smart POS Assistant", layout="wide")
st.title("Sarita's Smart POS Checkout & Combo Simulator")
st.caption("RCEL 506 Group Project | Customer Retention (Le Li) + Market Basket Combos (Toavina) + Menu Profitability (Gisela)")

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


# Helper function to turn frozenset({'cafe', 'huevo'}) into clean text 'cafe, huevo'
def format_items(item_set):
    return ", ".join(sorted(item_set))


# 2. Load data and models once and cache them for fast interaction
@st.cache_data
def load_menu_and_rules(csv_mtime):
    # Load Gisela's menu prices, categories & recipe food costs
    menu_df = pd.read_csv(os.path.join(DATA_DIR, "menu_item_costs.csv"))

    # Load Toavina's cleaned transactions and run Apriori association rules
    tx_df = pd.read_csv(os.path.join(DATA_DIR, "cleaned_transactions.csv"))
    transactions = []
    for raw_list in tx_df["items"]:
        transactions.append(ast.literal_eval(raw_list))

    encoder = TransactionEncoder()
    basket_matrix = encoder.fit(transactions).transform(transactions)
    basket_df = pd.DataFrame(basket_matrix, columns=encoder.columns_)

    itemsets = apriori(basket_df, min_support=50 / len(tx_df), use_colnames=True)
    rules = association_rules(itemsets, metric="confidence", min_threshold=0.30)
    rules["Antecedent"] = rules["antecedents"].apply(format_items)
    rules["Consequent"] = rules["consequents"].apply(format_items)

    # Load Le Li's 4-segment summary table
    personas_df = pd.read_csv(os.path.join(DATA_DIR, "sarita_personas_summary.csv"))
    return menu_df, rules, personas_df, len(tx_df)


@st.cache_resource
def load_retention_model():
    # Load Le Li's fitted Logistic Regression Pipeline (StandardScaler + LogisticRegression)
    model_path = os.path.join(DATA_DIR, "retention_unweighted_pipeline.joblib")
    return joblib.load(model_path)


menu_csv_mtime = os.path.getmtime(os.path.join(DATA_DIR, "menu_item_costs.csv"))
menu_df, rules_df, personas_df, total_tx = load_menu_and_rules(menu_csv_mtime)
retention_pipe = load_retention_model()
menu_lookup = menu_df.set_index("item_name")

# Helper function to show item name with its price in dropdowns
def show_item_with_price(item_name):
    if item_name in menu_lookup.index:
        p = float(menu_lookup.loc[item_name, "price"])
        return f"{item_name} (${p:.2f})"
    return item_name


# Use 3 clean tabs so the main simulator stays front and center
tab1, tab2, tab3 = st.tabs([
    "1. Interactive POS Simulator",
    "2. Market Basket Explorer (Toavina)",
    "3. Customer Segments & Menu Margins (Le & Gisela)"
])


# =====================================================================
# TAB 1: INTERACTIVE POS CHECKOUT SIMULATOR (TEAM CLOSED-LOOP)
# =====================================================================
with tab1:
    left_col, right_col = st.columns([1, 1.35], gap="large")

    with left_col:
        st.subheader("Step 1: Enter Customer & Current Order")

        # A. Visit history inputs (for Le Li's retention & overdue model)
        checkout_date = datetime.date(2026, 6, 1)
        last_visit_date = st.date_input(
            "Customer's last visit date (Checkout date = 2026-06-01)",
            value=datetime.date(2026, 5, 10),
            min_value=datetime.date(2025, 1, 2),
            max_value=datetime.date(2026, 5, 31)
        )
        recency_days = (checkout_date - last_visit_date).days

        c1, c2 = st.columns(2)
        with c1:
            prior_visits = st.number_input("Prior visit days", min_value=2, max_value=40, value=3, step=1)
        with c2:
            usual_gap = st.number_input("Usual days between visits", min_value=3, max_value=90, value=14, step=1)

        meal_time = st.radio(
            "Meal period today",
            ["Breakfast (6-11am)", "Lunch (11am-3pm)", "Dinner / Late (3pm-4am)"],
            index=2,
            horizontal=True
        )
        is_dine_in = st.checkbox("Dine-In order (uncheck for To-Go)", value=True)

        # B. Browse by category first, then pick dish(es) ordered today
        category_list = [
            "Tacos & Main Plates (Trompo / Bistec / Birria)",
            "Breakfast & Eggs (Huevos / Chilaquiles)",
            "Tortas, Quesadillas & Specialties",
            "Soups & Caldos (Menudo / Pozole)",
            "Drinks (Aguas / Cafe / Soda)",
            "Sides, Kids & Sweet (Charros / Pancakes)",
            "All Categories"
        ]
        chosen_cat = st.selectbox("Browse menu by category", options=category_list, index=0)

        if chosen_cat == "All Categories":
            cat_items = menu_df["item_name"].tolist()
        else:
            cat_items = menu_df[menu_df["category"] == chosen_cat]["item_name"].tolist()

        # Keep any already-selected items in the list when switching categories
        if "picked_items" not in st.session_state:
            st.session_state["picked_items"] = ["orden de trompo"]

        available_items = list(dict.fromkeys(st.session_state["picked_items"] + cat_items))
        selected_items = st.multiselect(
            "Select item(s) ordered today",
            options=available_items,
            key="picked_items",
            format_func=show_item_with_price
        )

        # C. Coupon discount slider (for Gisela's margin test)
        coupon_discount = st.slider(
            "14-Day Coupon Discount on Recommended Add-On ($)",
            min_value=0.0,
            max_value=4.0,
            value=1.5,
            step=0.5
        )

    with right_col:
        st.subheader("Step 2: Live Model Results")

        if not selected_items:
            st.warning("Please select at least one menu item on the left to start.")
        else:
            # --- PART A: LE LI'S RETENTION & SEGMENT PREDICTION ---
            basket_rows = menu_lookup.loc[selected_items].reset_index()
            current_price = float(basket_rows["price"].sum())
            current_cost = float(basket_rows["unit_cost"].sum())
            current_profit = current_price - current_cost

            has_food = int((basket_rows["role"] == "Food").any())
            has_drink_side = int(basket_rows["role"].isin(["Drink", "Side"]).any())
            has_pairing = int(has_food == 1 and has_drink_side == 1)

            overdue_ratio = recency_days / max(3.0, float(usual_gap))
            is_bfast = 1.0 if "Breakfast" in meal_time else 0.0
            basket_cats = int(basket_rows["category"].nunique())
            est_cats = min(6, basket_cats + (1 if prior_visits >= 3 else 0))

            # Build 1-row feature table matching our notebook's 10 model features
            X_customer = pd.DataFrame([{
                "recency_days": recency_days,
                "log_recency": np.log1p(recency_days),
                "avg_gap": float(usual_gap),
                "log_overdue": np.log1p(overdue_ratio),
                "visit_days": prior_visits,
                "avg_spend": current_price,
                "breakfast_rate": is_bfast,
                "dine_in_rate": 1.0 if is_dine_in else 0.0,
                "pairing_rate": float(has_pairing),
                "unique_cats": est_cats
            }])
            return_prob = float(retention_pipe.predict_proba(X_customer)[0, 1])

            # Assign behavioral segment label
            if is_bfast == 1.0:
                segment_label = "Breakfast-Focused"
            elif current_price >= 45.0:
                segment_label = "Higher-Spend Dine-In"
            elif has_pairing == 0 and current_price < 28.0:
                segment_label = "Smaller Baskets / Low Pairing"
            else:
                segment_label = "Lunch/Dinner Dine-In"

            st.markdown("#### A. Customer Return Risk & POS Receipt Action (Le Li)")
            m1, m2, m3 = st.columns(3)
            m1.metric("Days Away / Overdue", f"{recency_days}d ({overdue_ratio:.2f}x)")
            m2.metric("90-Day Return Prob.", f"{return_prob:.1%}")
            m3.metric("Customer Segment", segment_label)

            if is_bfast == 1.0:
                st.info("POS Action: Breakfast grew +12.3% YoY with highest loyalty - print QR club invite only (no discount needed).")
            elif overdue_ratio < 1.0:
                st.info("POS Action: Customer is on schedule (< 1.0x usual gap) - skip coupon to protect profit margin.")
            elif overdue_ratio <= 3.0:
                st.success("POS Action: ELIGIBLE (1.0x - 3.0x overdue)! Print 14-Day Combo Coupon + Bilingual QR on receipt.")
            else:
                st.warning("POS Action: Heavily lapsed (> 3.0x usual gap, low natural return odds) - high churn risk.")

            st.divider()

            # --- PART B: TOAVINA'S MARKET BASKET RECOMMENDATION ---
            st.markdown("#### B. Recommended Add-On Item (Toavina - Apriori)")
            selected_set = set(selected_items)

            # Find rules where antecedent items are in the current order and consequent is a new item
            matched_list = []
            for _, r in rules_df.iterrows():
                ant = r["antecedents"]
                con = r["consequents"]
                if ant.issubset(selected_set) and len(con) == 1:
                    rec_item = list(con)[0]
                    if rec_item not in selected_set and rec_item in menu_lookup.index:
                        matched_list.append({
                            "Based On": r["Antecedent"],
                            "Recommended Item": rec_item,
                            "Confidence (%)": round(r["confidence"] * 100, 1),
                            "Lift": round(r["lift"], 2)
                        })

            if matched_list:
                rec_table = pd.DataFrame(matched_list).drop_duplicates(subset=["Recommended Item"])
                rec_table = rec_table.sort_values(["Confidence (%)", "Lift"], ascending=False)
                st.dataframe(rec_table.head(5), width="stretch", hide_index=True)
                rec_options = rec_table["Recommended Item"].tolist()
            else:
                st.caption("No direct Apriori rule for this exact selection - showing top high-synergy store drinks/sides:")
                rec_options = [x for x in ["agua de sabor", "cafe", "limonada", "horchata", "charros preparados"] if x not in selected_set]

            chosen_addon = st.selectbox("Choose recommended item to bundle with coupon:", options=rec_options)

            st.divider()

            # --- PART C: GISELA'S PROFITABILITY & FEASIBILITY CHECK ---
            st.markdown("#### C. Bundle Profit & Margin Feasibility (Gisela)")
            addon_row = menu_lookup.loc[chosen_addon]
            addon_price = float(addon_row["price"])
            addon_cost = float(addon_row["unit_cost"])

            # Do not let discount exceed the add-on item's price
            effective_discount = min(coupon_discount, addon_price)
            new_total_price = current_price + addon_price - effective_discount
            new_total_cost = current_cost + addon_cost
            new_total_profit = new_total_price - new_total_cost
            extra_profit = new_total_profit - current_profit
            new_food_cost_pct = (new_total_cost / new_total_price) * 100 if new_total_price > 0 else 100.0

            p1, p2, p3 = st.columns(3)
            p1.metric("Current Order Profit", f"${current_profit:.2f}", f"Price ${current_price:.2f}")
            p2.metric(
                f"Bundle Profit (-${effective_discount:.2f} off)",
                f"${new_total_profit:.2f}",
                f"{extra_profit:+.2f} vs. current"
            )
            p3.metric("Bundle Food Cost %", f"{new_food_cost_pct:.1f}%", "Target <= 35%")

            # Feasibility rule: positive profit and food cost <= 35% restaurant benchmark
            if new_total_profit > 0 and new_food_cost_pct <= 35.0 and extra_profit >= 0:
                st.success(
                    f"FEASIBLE & PROFITABLE: Adding '{chosen_addon}' (${addon_price:.2f} price, ${addon_cost:.2f} recipe cost) "
                    f"with a ${effective_discount:.2f} coupon STILL adds +${extra_profit:.2f} net profit at {new_food_cost_pct:.1f}% food cost!"
                )
            elif new_total_profit > 0 and new_food_cost_pct <= 35.0:
                st.warning(
                    f"ACCEPTABLE FOR RETENTION ONLY: Bundle stays healthy ({new_food_cost_pct:.1f}% food cost), "
                    f"but coupon reduces today's profit by ${ abs(extra_profit):.2f}. Offer ONLY to 1.0x-3.0x overdue diners!"
                )
            else:
                st.error(
                    f"NOT FEASIBLE: Food cost hits {new_food_cost_pct:.1f}% (> 35% limit). "
                    f"Lower the coupon discount or pair a high-margin drink like 'agua de sabor' ($0.39 cost) or 'horchata' ($0.18 cost)."
                )

            # Show transparent line-by-line cost breakdown table
            breakdown_df = basket_rows[["item_name", "role", "price", "unit_cost", "unit_profit"]].copy()
            addon_summary = pd.DataFrame([{
                "item_name": f"+ {chosen_addon} (with -${effective_discount:.2f} coupon)",
                "role": addon_row["role"],
                "price": round(addon_price - effective_discount, 2),
                "unit_cost": addon_cost,
                "unit_profit": round(addon_price - effective_discount - addon_cost, 2)
            }])
            full_bill = pd.concat([breakdown_df, addon_summary], ignore_index=True)
            full_bill.columns = ["Item", "Category Role", "Net Price ($)", "Recipe Cost ($)", "Gross Profit ($)"]
            st.dataframe(full_bill, width="stretch", hide_index=True)


# =====================================================================
# TAB 2: TOAVINA'S MARKET BASKET EXPLORER
# =====================================================================
with tab2:
    st.subheader(f"Market Basket Association Rules ({total_tx:,} Cleaned Transactions)")
    plot_data = rules_df.copy()
    plot_data["Support (%)"] = (plot_data["support"] * 100).round(2)
    plot_data["Confidence (%)"] = (plot_data["confidence"] * 100).round(1)
    plot_data["Lift"] = plot_data["lift"].round(2)

    f1, f2 = st.columns(2)
    with f1:
        min_conf = st.slider("Minimum Confidence (%)", 30.0, 80.0, 45.0, step=5.0)
    with f2:
        min_lift = st.slider("Minimum Lift", 1.0, 8.0, 2.0, step=0.5)

    filtered_rules = plot_data[
        (plot_data["Confidence (%)"] >= min_conf) &
        (plot_data["Lift"] >= min_lift)
    ]

    fig_mba = px.scatter(
        filtered_rules,
        x="Support (%)",
        y="Confidence (%)",
        size="Lift",
        hover_data=["Antecedent", "Consequent", "Lift"],
        title=f"Association Rules ({len(filtered_rules)} rules shown)"
    )
    st.plotly_chart(fig_mba, width="stretch")
    st.dataframe(
        filtered_rules[["Antecedent", "Consequent", "Support (%)", "Confidence (%)", "Lift"]].sort_values("Lift", ascending=False),
        width="stretch",
        hide_index=True
    )


# =====================================================================
# TAB 3: LE'S SEGMENTS & GISELA'S MENU PROFITABILITY OVERVIEW
# =====================================================================
with tab3:
    col_seg, col_menu = st.columns(2, gap="large")

    with col_seg:
        st.subheader("2026 vs. 2025 Card Sales Change by Segment (Le Li)")
        seg_plot = personas_df.sort_values("Diff_$", ascending=True).copy()
        seg_plot["Revenue Change ($K)"] = (seg_plot["Diff_$"] / 1000.0).round(1)
        fig_seg = px.bar(
            seg_plot,
            x="Revenue Change ($K)",
            y="persona_name",
            orientation="h",
            text="Revenue Change ($K)",
            title="Jan 2 - Aug 31 Tracked Single-Card Revenue Change ($K)"
        )
        st.plotly_chart(fig_seg, width="stretch")

    with col_menu:
        st.subheader("Top Menu Items: Price, Recipe Cost & Margin (Gisela)")
        top_menu = menu_df[["item_name", "category", "units_sold", "price", "unit_cost", "unit_profit", "food_cost_pct"]].head(25).copy()
        top_menu.columns = ["Item", "Category", "Units Sold", "Price ($)", "Food Cost ($)", "Profit ($)", "Food Cost (%)"]
        st.dataframe(top_menu, width="stretch", hide_index=True)
