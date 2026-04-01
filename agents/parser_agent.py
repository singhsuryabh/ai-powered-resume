import anthropic


def parse_resume(resume_text: str, client: anthropic.Anthropic) -> dict:
    """
    Parse raw resume text into structured data using Claude.
    Returns a dict with keys: name, email, phone, skills, experience, education, summary.
    """
    prompt = f"""You are a resume parser. Extract structured information from the resume below.

Return ONLY a JSON object with these exact keys:
- name (string)
- email (string)
- phone (string)
- skills (list of strings)
- experience (list of objects with: title, company, duration, description)
- education (list of objects with: degree, institution, year)
- summary (2-3 sentence professional summary)

Resume:
{resume_text}

Return only valid JSON, no extra text."""

    with client.messages.stream(
        model="claude-haiku-4-5",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        response = stream.get_final_message()

    raw = next(b.text for b in response.content if b.type == "text")

    import json
    # Strip markdown code fences if present
    clean = raw.strip()
    if clean.startswith("```"):
        clean = clean.split("```")[1]
        if clean.startswith("json"):
            clean = clean[4:]
    clean = clean.strip().rstrip("```").strip()

    return json.loads(clean)
