"""Async ContentFlow SDK usage."""

import asyncio

from contentflow import AsyncContentFlow


async def main() -> None:
    async with AsyncContentFlow(api_key="pk_live_...") as client:
        # Submit and wait in one call
        job = await client.jobs.create_and_wait(
            youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        )
        print(f"Job {job.id} completed!")

        # Fetch results concurrently
        summary, speakers, entities = await asyncio.gather(
            client.jobs.get_summary(job.id),
            client.jobs.get_speakers(job.id),
            client.jobs.get_entities(job.id),
        )

        print(f"Summary: {summary.summaries[0].content[:200]}...")
        print(f"Speakers: {[s.speaker_name for s in speakers.speakers]}")
        print(f"Entities: {[e.canonical_name for e in entities.entities[:5]]}")


if __name__ == "__main__":
    asyncio.run(main())
