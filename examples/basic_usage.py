"""Basic ContentFlow SDK usage — submit a video and get results."""

from contentflow import ContentFlow

client = ContentFlow(api_key="pk_live_...")

# Submit a YouTube video for transcription
job = client.jobs.create(youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ")
print(f"Job created: {job.id} (status: {job.status})")

# Wait for completion (polls with exponential backoff)
job = client.jobs.wait(job.id, timeout=600)
print(f"Job completed! Duration: {job.audio_duration}s, Speakers: {job.speaker_count}")

# Get the AI summary
summary = client.jobs.get_summary(job.id)
for s in summary.summaries:
    print(f"\n--- {s.prompt_type} ---")
    print(s.content)

# Get identified speakers
speakers = client.jobs.get_speakers(job.id)
for speaker in speakers.speakers:
    print(f"  {speaker.speaker_name} — {speaker.role_in_content} @ {speaker.company_org}")

# Download transcript as markdown
transcript_md = client.jobs.get_transcript(job.id, format="markdown")
print(transcript_md[:500])

# Get entities and topics
entities = client.jobs.get_entities(job.id)
topics = client.jobs.get_topics(job.id)
print(f"\nEntities: {[e.canonical_name for e in entities.entities[:5]]}")
print(f"Topics: {[t.name for t in topics.topics[:5]]}")

client.close()
