"""Async audit — run multiple audits concurrently."""

import asyncio

from myaifingerprint import AsyncMAIF


async def main():
    async with AsyncMAIF("your-api-key") as client:
        # Launch 3 audits concurrently
        tasks = [
            client.audit("OpenAI", entity_type="business"),
            client.audit("Anthropic", entity_type="business"),
            client.audit("Google DeepMind", entity_type="business"),
        ]
        results = await asyncio.gather(*tasks)

        for r in results:
            print(f"{r.entity.name}: visibility={r.visibility_score}")
            print(f"  {r.identity[:120]}...")
            print()


asyncio.run(main())
