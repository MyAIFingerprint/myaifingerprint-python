"""Quick audit — 3 lines of code."""

from myaifingerprint import MAIF

client = MAIF("your-api-key")
result = client.audit("Elon Musk")
print(result.consensus.identity)
