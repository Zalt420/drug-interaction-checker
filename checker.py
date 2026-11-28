import re

# Map common drug classes to generic member names
DRUG_CLASSES = {
    "nsaid": ["ibuprofen", "naproxen", "aspirin", "celecoxib", "meloxicam", "diclofenac"],
    "nsaids": ["ibuprofen", "naproxen", "aspirin", "celecoxib", "meloxicam", "diclofenac"],
    "ssri": ["sertraline", "fluoxetine", "escitalopram", "citalopram", "paroxetine"],
    "ssris": ["sertraline", "fluoxetine", "escitalopram", "citalopram", "paroxetine"],
    "ace inhibitor": ["lisinopril", "enalapril", "ramipril", "benazepril"],
    "ace inhibitors": ["lisinopril", "enalapril", "ramipril", "benazepril"],
    "anticoagulant": ["warfarin", "apixaban", "rivaroxaban", "heparin"],
    "anticoagulants": ["warfarin", "apixaban", "rivaroxaban", "heparin"],
}


def term_in_text(term: str, text: str) -> bool:
    """Check if an exact word or phrase appears in text using regex boundaries."""
    if len(term) < 3:
        return False
    pattern = rf"\b{re.escape(term.lower())}\b"
    return bool(re.search(pattern, text.lower()))


def extract_relevant_sentences(text: str, keywords: set[str]) -> list[str]:
    """Pull sentences from label text that mention any matched keyword."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    matched = []
    for sentence in sentences:
        if any(term_in_text(kw, sentence) for kw in keywords):
            matched.append(sentence.strip())
    return matched[:3]  # Return up to 3 excerpts for readability


def run_safety_check(drug_records: list[dict], conditions: list[str]) -> dict:
    """Cross-check all drug pairs for interactions and screen against conditions."""
    interaction_alerts = []
    contraindication_alerts = []

    # 1. Pairwise Drug-Drug Interaction Screening
    for i, drug_a in enumerate(drug_records):
        for j, drug_b in enumerate(drug_records):
            if i == j:
                continue

            search_terms = set(drug_b["aliases"])
            # Include any drug classes that drug_b belongs to
            for class_name, members in DRUG_CLASSES.items():
                if any(alias in members for alias in drug_b["aliases"]):
                    search_terms.add(class_name)

            matched_terms = {term for term in search_terms if term_in_text(term, drug_a["interactions_text"])}

            if matched_terms:
                excerpts = extract_relevant_sentences(drug_a["interactions_text"], matched_terms)
                interaction_alerts.append({
                    "source_drug": drug_a["query_name"],
                    "interacting_drug": drug_b["query_name"],
                    "matched_terms": sorted(matched_terms),
                    "excerpts": excerpts,
                })

    # 2. Condition / Contraindication Screening
    for drug in drug_records:
        combined_warnings = f"{drug['contraindications_text']} {drug['warnings_text']}"
        for cond in conditions:
            if term_in_text(cond, combined_warnings):
                excerpts = extract_relevant_sentences(combined_warnings, {cond})
                contraindication_alerts.append({
                    "drug": drug["query_name"],
                    "condition": cond,
                    "excerpts": excerpts,
                })

    return {
        "interactions": interaction_alerts,
        "contraindications": contraindication_alerts,
    }
