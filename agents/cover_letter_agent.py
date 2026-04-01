import json
import anthropic


def stream_cover_letter(parsed_resume: dict, target_job: dict, client: anthropic.Anthropic):
    """Generator that streams a tailored cover letter token by token."""
    resume_summary = json.dumps(parsed_resume, indent=2)

    prompt = f"""You are an expert career coach and professional writer.
Write a compelling, personalized cover letter for this candidate applying to the job below.

Candidate Resume:
{resume_summary}

Target Job: {target_job['title']} at {target_job['company']}
Job Description: {target_job['description']}

Write a 3-4 paragraph cover letter that:
1. Opens with a strong, specific hook that ties the candidate's background directly to this role
2. Highlights 2-3 concrete achievements/skills that match the job requirements (use numbers where possible)
3. Briefly addresses any skill gaps positively — framing them as growth opportunities
4. Closes confidently with a clear call to action

Rules:
- Do NOT start with "I am writing to express my interest"
- Do NOT use generic filler phrases
- Sound human, confident, and specific — not robotic
- Keep it under 400 words

Write the cover letter directly. No titles, no "Cover Letter:" header, no extra explanation."""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for text in stream.text_stream:
            yield text
