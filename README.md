# Lulu Insights Streamlit Dashboard (Matplotlib Only) — v2

## Quick Start (Local)
1) Put `lulu_all_combined_dataset.csv` in the **same folder** as `app.py`.
2) (Optional) Create a virtual environment.
3) Install deps:
   ```bash
   pip install -r requirements.txt
   ```
4) Run the app:
   ```bash
   streamlit run app.py
   ```

## Notes
- Uses **matplotlib only** (no Plotly, no seaborn).
- Robust charting helpers avoid KeyError/ShapeError by normalizing count columns to `label`/`count`.
- Sidebar filters: Segment, Category, Brand, Loyalty Tier, Gender (auto-detected).
- Download the filtered view from the **Overview** tab.