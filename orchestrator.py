import os
import anthropic
from dotenv import load_dotenv

from utils.pdf_utils import extract_text_from_pdf
from agents.parser_agent import parse_resume
from agents.matcher_agent import match_jobs
from agents.rewriter_agent import rewrite_resume

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"), override=True)


def get_client() -> anthropic.Anthropic:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your-api-key-here":
        raise ValueError("Please set your ANTHROPIC_API_KEY in the .env file.")
    return anthropic.Anthropic(api_key=api_key)


def run_pipeline(pdf_file, job_listings: list[dict], target_job_index: int = 0):
    """
    Full multi-agent pipeline:
    1. Parse resume PDF
    2. Match against job listings
    3. Rewrite resume for top/selected job

    Returns:
        parsed_resume, matched_jobs, rewrite_suggestions
    """
    client = get_client()

    # Step 1: Extract + Parse
    resume_text = extract_text_from_pdf(pdf_file)
    parsed_resume = parse_resume(resume_text, client)

    # Step 2: Match jobs
    matched_jobs = match_jobs(parsed_resume, job_listings, client)

    # Step 3: Rewrite for selected job
    target_job = matched_jobs[target_job_index]
    rewrite_suggestions = rewrite_resume(parsed_resume, target_job, client)

    return parsed_resume, matched_jobs, rewrite_suggestions
