import anthropic
import json


def match_jobs(parsed_resume: dict, job_listings: list[dict], client: anthropic.Anthropic) -> list[dict]:
    """
    Score all jobs in a single Claude API call instead of one call per job.
    Massively faster — one round trip regardless of how many jobs there are.
    """
    resume_summary = json.dumps(parsed_resume, indent=2)

    # Build a compact job list for the prompt
    jobs_text = ""
    for i, job in enumerate(job_listings):
        jobs_text += f"\nJob {i} — {job['title']} at {job['company']}\n{job['description'][:400]}\n"

    prompt = f"""You are a job matching expert. Score how well this resume matches each job below.

Resume:
{resume_summary}

Jobs to score:
{jobs_text}

Return ONLY a JSON array with one object per job, in the same order as listed above.
Each object must have:
- index (integer, matching the job number above)
- score (integer 0-100)
- match_reason (2-3 sentences explaining the score)
- strengths (list of 3 candidate strengths relevant to this role)
- missing_skills (list of 3 skills the candidate lacks for this role)

Return only valid JSON array, no extra text."""

    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        response = stream.get_final_message()

    raw = next(b.text for b in response.content if b.type == "text")
    clean = raw.strip()
    if clean.startswith("```"):
        clean = clean.split("```")[1]
        if clean.startswith("json"):
            clean = clean[4:]
    clean = clean.strip().rstrip("```").strip()

    scores = json.loads(clean)

    # Merge scores back into job listings
    results = []
    for score_data in scores:
        idx = score_data.get("index", 0)
        if idx < len(job_listings):
            results.append({**job_listings[idx], **score_data})

    # Sort by score descending
    results.sort(key=lambda x: x.get("score", 0), reverse=True)
    return results
