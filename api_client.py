import requests

FDA_LABEL_URL = "https://api.fda.gov/drug/label.json"


def fetch_drug_data(drug_name: str) -> dict | None:
    """Fetch FDA label metadata, drug interactions, and contraindications."""
    clean_name = drug_name.strip()
    query = f'(openfda.brand_name:"{clean_name}" OR openfda.generic_name:"{clean_name}")'
    params = {"search": query, "limit": 1}

    try:
        response = requests.get(FDA_LABEL_URL, params=params, timeout=10)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        results = response.json().get("results", [])
        if not results:
            return None

        label = results[0]
        openfda = label.get("openfda", {})

        # Collect all known brand, generic, and active substance names
        aliases = {clean_name.lower()}
        for key in ("brand_name", "generic_name", "substance_name"):
            for item in openfda.get(key, []):
                aliases.add(item.lower())

        return {
            "query_name": clean_name,
            "generic_names": openfda.get("generic_name", [clean_name]),
            "brand_names": openfda.get("brand_name", []),
            "aliases": aliases,
            "interactions_text": " ".join(label.get("drug_interactions", [])),
            "contraindications_text": " ".join(label.get("contraindications", [])),
            "warnings_text": " ".join(label.get("warnings", []) or label.get("warnings_and_cautions", [])),
        }
    except requests.RequestException:
        return None
