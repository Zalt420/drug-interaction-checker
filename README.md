# Drug-Drug Interaction & Contraindication Checker

A Python and Streamlit application that queries the **openFDA Drug Labeling API** to screen medication lists for potential drug-drug interactions and check labels against patient conditions or contraindications.

## Features
- Looks up FDA drug labeling data by brand or generic medication name.
- Normalizes aliases and maps medications to common drug classes (such as NSAIDs, SSRIs, ACE inhibitors, and anticoagulants).
- Uses word-boundary matching to extract relevant warning excerpts.
- Provides an interactive web interface built with Streamlit.

## Run Locally
pip install -r requirements.txt
streamlit run app.py

## Disclaimer
Educational and portfolio project only. Do not use for medical or clinical decision-making.

