# Zippto Night Owl — CFO Executive Memo

**To:** Chief Financial Officer, Zippto  
**From:** Prince Kumar, Data Analyst  
**Date:** 27 December 2026  
**Subject:** Financial Viability & Action Plan for Late-Night Delivery (00:00–04:00 IST)

---

## 1. Executive Decision: **MODIFY (Do Not Shut Down)**
Do **not** stop late-night delivery across all cities. Night orders are **variable-margin positive** across every city (generating **₹14.29 lakh** before fixed store costs), and the current **-₹6.32 lakh** net loss is driven entirely by low order density against the **₹2,300/store/night** fixed dark-store cost in Hyderabad and Gurugram.  
**Recommendation:** Keep **Bengaluru** and **Mumbai** running while optimizing their store count/utilization, and temporarily **consolidate or pause** low-density night-enabled stores in **Hyderabad** and **Gurugram** until order volume crosses break-even.

---

## 2. Three Strongest Pieces of Evidence

1. **Night vs. Day Unit Economics (Fixed Cost, Not Variable Cost, Drives the Loss):**  
   * **Night (29,343 orders):** GMV **₹1.39 Cr** | Net Revenue **₹33.37 L** | Rider Cost **₹17.02 L** | Packaging **₹2.05 L** | Fixed Store Cost **₹20.61 L** → **Total Contribution: -₹6.32 L (-₹21.52/order)**.  
   * **Day (144,383 orders):** GMV **₹8.31 Cr** | Net Revenue **₹2.01 Cr** | Rider Cost **₹50.26 L** | Packaging **₹10.11 L** | Fixed Store Cost **₹0** → **Total Contribution: +₹1.40 Cr (+₹97.17/order)**.  
   * *Key Insight:* Before fixed store costs, night orders actually earn **+₹48.71/order** on average. Break-even requires **~47.2 orders/store/night** at current basket economics (AOV **₹475.08** vs. Day **₹575.30**).

2. **City-Level Profitability Shows a Sharp Split:**  
   Every city carries **₹5,15,200** in fixed night store costs, making order volume the deciding factor:
   * **Hyderabad (Worst):** 5,061 orders | **-₹52.14/order** (**-₹2.64 L** total)
   * **Gurugram:** 5,239 orders | **-₹50.65/order** (**-₹2.65 L** total)
   * **Mumbai:** 8,973 orders | **-₹9.41/order** (**-₹84.4 K** total)
   * **Bengaluru (Near Break-Even):** 10,070 orders | **-₹1.77/order** (**-₹17.8 K** total)

3. **Strong Habit Formation & Statistically Significant Experiment Lift:**  
   * **85.72% night repeat rate** (customers placing 2+ night orders since launch) confirms strong organic retention, alongside better **on-time delivery (80.31% night vs. 66.58% day)**.  
   * **Free-delivery experiment:** **0.7467** night orders/user (Free Delivery) vs. **0.6501** (Control) — a **+14.85% lift** (**p = 1.66 × 10⁻¹⁰**, 95% CI diff: **[0.0678, 0.1258]**).

---

## 3. Recommended Actions (Next 30 Days)
1. **Bengaluru & Mumbai:** Keep live; introduce a small minimum-order value (e.g., ₹299+) or targeted night bundles to close the remaining **₹1.77–₹9.41/order** gap to profitability.
2. **Hyderabad & Gurugram:** Consolidate night coverage into fewer hub stores (cutting fixed store-night cost) rather than exiting both cities completely.
3. **Investigate Night Refund Rate:** Night refunds (**3.71%**) are more than double day refunds (**1.66%**). Auditing late-night SKU stockouts and order accuracy can directly improve margin.

---

## 4. Risks & Limitations
* **Novelty Effect:** The **+14.85%** free-delivery lift should be monitored for decay over longer periods beyond the 8-week post-launch window.
* **Fixed Cost Assumption:** The analysis assumes a flat **₹2,300/store/night** regardless of store footprint, shift staffing, or actual zero-order closures.
* **Unmeasured Day-Time Spillover:** Potential positive halo effects on customers' daytime ordering frequency are not included in the night P&L.

---

## 5. AI Judgment & Verification (M7)
* **Where AI helped:** Scaffolding the Pandas data-cleaning pipeline, automated `pytest` assertions, unit-economics aggregation logic, and the interactive dark-mode Streamlit/Plotly dashboard.
* **How I verified it:** Ran automated tests (`tests/test_cleaning.py`), reconciled **100% of refund links** (`10,005 / 10,005`), verified the **102,224 raw UTC timestamps** converted to IST before night classification, and ensured all **16 night-enabled stores** (including zero-order store-nights) were included in the fixed cost pool.
* **One place AI was wrong (caught & fixed):** An initial version of the cleaning summary ran `raw.duplicated()` *after* normalizing city spellings and IST timestamps, which inflated `raw_exact_duplicate_rows` from **1,133** to **2,155**. I caught the discrepancy by running a direct check on the untouched raw `orders.csv` and documented **3,702** as the verified duplicate order rows removed (Q10).