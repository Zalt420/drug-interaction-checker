import streamlit as st
from api_client import fetch_drug_data
from checker import run_safety_check

st.set_page_config(page_title="Drug Interaction & Contraindication Checker", layout="centered")

st.title("Drug-Drug Interaction & Contraindication Checker")
st.caption("Educational pharmacology prototype powered by the openFDA Drug Labeling API.")

with st.form("checker_form"):
    meds_input = st.text_input(
        "Enter Medications (comma-separated)",
        value="Warfarin, Ibuprofen, Lisinopril",
        help="Use brand or generic names (e.g., Advil, Ibuprofen, Metformin).",
    )
    conditions_input = st.text_input(
        "Patient Conditions / Allergies (optional, comma-separated)",
        value="Pregnancy, Bleeding",
    )
    submitted = st.form_submit_button("Run Safety Screen")

if submitted:
    med_list = [m.strip() for m in meds_input.split(",") if m.strip()]
    cond_list = [c.strip() for c in conditions_input.split(",") if c.strip()]

    if len(med_list) < 1:
        st.warning("Please enter at least one medication.")
    else:
        records = []
        with st.spinner("Querying FDA drug labels..."):
            for med in med_list:
                data = fetch_drug_data(med)
                if data:
                    records.append(data)
                else:
                    st.error(f"Could not locate an FDA drug label for '{med}'.")

        if records:
            results = run_safety_check(records, cond_list)

            st.subheader("1. Drug-Drug Interaction Results")
            if results["interactions"]:
                for alert in results["interactions"]:
                    st.warning(
                        f"**{alert['source_drug']}** label flags **{alert['interacting_drug']}** "
                        f"(matched: {', '.join(alert['matched_terms'])})"
                    )
                    for excerpt in alert["excerpts"]:
                        st.write(f"> {excerpt}")
            else:
                st.success("No direct interaction matches found across the entered medications.")

            if cond_list:
                st.subheader("2. Contraindication & Condition Screen")
                if results["contraindications"]:
                    for alert in results["contraindications"]:
                        st.error(
                            f"**{alert['drug']}** label contains warnings/contraindications for **{alert['condition']}**"
                        )
                        for excerpt in alert["excerpts"]:
                            st.write(f"> {excerpt}")
                else:
                    st.success("No direct label matches found for the listed conditions.")

st.divider()
st.info("Disclaimer: Built for educational and portfolio demonstration only. Not clinical or medical advice.")
