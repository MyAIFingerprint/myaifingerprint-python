"""Audit a local business — show city-level intelligence."""

from myaifingerprint import MAIF

client = MAIF("your-api-key")

# Audit a local business
result = client.audit(
    "Joe's Pizza",
    entity_type="business",
    city="New York",
    email="owner@joespizza.com",  # optional: sends press release
)

print(f"Entity: {result.entity.name}")
print(f"Visibility: {result.visibility_score}/100")
print(f"Identity: {result.identity}")
print(f"Models queried: {result.models_queried}")
print(f"Cost: ${result.total_cost:.4f}")

# Check what AI models say
for snap in result.snapshots:
    print(f"\n  {snap.model}: visibility={snap.visibility}")
