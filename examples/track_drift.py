"""Track perception drift over time."""

from myaifingerprint import MAIF

client = MAIF("your-api-key")

# Browse politicians
politicians = client.browse("politician", per_page=10)
print(f"Tracking {politicians.total} politicians\n")

for entity in politicians.items:
    # Get mutation history
    mutations = client.mutations(entity.id)
    if mutations:
        print(f"📊 {entity.name} — {len(mutations)} perception shifts detected:")
        for m in mutations[:3]:
            print(f"   {m.field}: {m.old_value} → {m.new_value}")
        print()
    else:
        print(f"   {entity.name} — no drift detected yet")
