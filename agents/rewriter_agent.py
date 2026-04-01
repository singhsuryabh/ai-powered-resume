import anthropic


def rewrite_resume(parsed_resume: dict, target_job: dict, client: anthropic.Anthropic) -> dict:
    """
    Rewrite bullet points and suggest improvements for the resume
    tailored to a specific job.
    Returns a dict with improved bullet points and suggestions.
    """
    import json
    resume_summary = json.dumps(parsed_resume, indent=2)

    prompt = f"""You are an expert resume writer and career coach.
Rewrite and improve this resume specifically for the target job below.

Resume:
{resume_summary}

Target Job: {target_job['title']} at {target_job['company']}
Job Description: {target_job['description']}

Return ONLY a JSON object with:
- improved_summary (rewritten professional summary tailored to this role)
- improved_bullets (list of objects, each with:
    - original (the original bullet/description)
    - improved (the rewritten version — stronger, more specific, with metrics where possible)
)
- general_tips (list of 3-5 specific actionable suggestions to improve this resume for this role)
- keywords_to_add (list of keywords from the job description missing from the resume)

Return only valid JSON, no extra text."""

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

    return json.loads(clean)
