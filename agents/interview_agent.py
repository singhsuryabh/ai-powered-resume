import json
import anthropic


def generate_interview_prep(parsed_resume: dict, target_job: dict, client: anthropic.Anthropic) -> dict:
    """
    Generate interview questions + model answers based on the candidate's
    resume and the target job's requirements / skill gaps.
    """
    resume_summary = json.dumps(parsed_resume, indent=2)

    prompt = f"""You are an expert interview coach preparing a candidate for a job interview.

Candidate Resume:
{resume_summary}

Target Job: {target_job['title']} at {target_job['company']}
Job Description: {target_job['description']}
Match Score: {target_job.get('score', 'N/A')}/100
Skill Gaps: {target_job.get('missing_skills', [])}
Strengths: {target_job.get('strengths', [])}

Generate comprehensive interview prep materials. Return ONLY a JSON object with:

- behavioral_questions: list of 5 behavioral questions with model answers (STAR format)
  Each item: {{ "question": "...", "answer": "...", "tip": "one-line coaching tip" }}

- technical_questions: list of 5 technical/role-specific questions likely to be asked
  Each item: {{ "question": "...", "answer": "...", "tip": "one-line coaching tip" }}

- gap_questions: list of 3 questions about the candidate's skill gaps with strong suggested responses
  Each item: {{ "question": "...", "answer": "...", "tip": "one-line coaching tip" }}

- quick_tips: list of 5 specific interview tips for THIS role and company (not generic advice)

- opening_pitch: a 60-second "tell me about yourself" pitch tailored to this exact role

Make answers specific to the candidate's actual background — not generic.
Return only valid JSON, no extra text."""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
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
