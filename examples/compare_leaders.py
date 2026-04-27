"""Audit multiple entities and compare their perception."""

from myaifingerprint import MAIF

client = MAIF("your-api-key")

entities = ["Sam Altman", "Dario Amodei", "Demis Hassabis"]

for name in entities:
    result = client.audit(name, entity_type="public_figure")
    score = result.visibility_score or "N/A"
    print(f"{name}: visibility={score}, models={result.models_queried}")
    if result.network:
        connections = [e.get("name", "?") for e in result.network[:5]]
        print(f"  Connected to: {', '.join(connections)}")
    print()
