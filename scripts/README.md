# Data processing pipeline

Python scripts used to extract, clean, structure and visualise information from Ingamells' dictionary.

## Execution order

1. `01_extract_travellers.py` — PDF text extraction.
2. `02_quality_check.py` — Identification of data anomalies.
3. `03_clean_data.py` — Text cleaning and normalisation.
4. `04_presence.py` — Geographical and chronological interpretation.
5. `05_heatmap.py` — Interactive HTML visualisation.

The original source and intermediate datasets are maintained locally.
