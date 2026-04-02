import json
import os
import sys

# Ensure the project root is always on the path regardless of where streamlit is launched from
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import anthropic
import streamlit as st
from dotenv import load_dotenv

from agents.cover_letter_agent import stream_cover_letter
from agents.interview_agent import generate_interview_prep
from orchestrator import run_pipeline, get_client
from jobs import SAMPLE_JOBS
from utils.jobs_api import fetch_jobs, fetch_real_jobs, MUSE_CATEGORIES, MUSE_LEVELS
from utils.url_scraper import scrape_job_description
from database import (
    init_db, upsert_user, get_user,
    save_application, get_applications,
    update_application_status, delete_application,
    save_resume, get_resumes,
)

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"), override=True)

# Support Streamlit Cloud secrets
try:
    if "ANTHROPIC_API_KEY" in st.secrets:
        os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
except Exception:
    pass
init_db()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="ResumeAI", page_icon="⚡", layout="wide")

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #0a0c14; color: #e2e8f0; }

/* Hero */
.hero { text-align: center; padding: 2.5rem 1rem 1.5rem; }
.hero h1 { font-size: 2.8rem; font-weight: 800;
    background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: 0.3rem; }
.hero p { color: #8892a4; font-size: 1.05rem; }

/* Cards */
.card {
    background: #141824; border: 1px solid #1e2535;
    border-radius: 14px; padding: 1.2rem 1.4rem; margin-bottom: 0.8rem;
}
.card-accent { border-left: 3px solid #667eea; }

/* Score */
.score-ring {
    font-size: 2rem; font-weight: 800; text-align: center;
    padding: 0.5rem; border-radius: 50%; width: 70px; height: 70px;
    display: flex; align-items: center; justify-content: center;
}
.score-high { color: #2ecc71; }
.score-mid  { color: #f39c12; }
.score-low  { color: #e74c3c; }

/* Kanban columns */
.kanban-col {
    background: #141824; border-radius: 12px;
    padding: 1rem; min-height: 200px; border: 1px solid #1e2535;
}
.kanban-title {
    font-weight: 700; font-size: 0.85rem; text-transform: uppercase;
    letter-spacing: 0.08em; color: #8892a4; margin-bottom: 0.8rem;
}
.kanban-card {
    background: #1e2535; border-radius: 8px;
    padding: 0.7rem 0.9rem; margin-bottom: 0.5rem; font-size: 0.88rem;
}

/* Pills */
.pill {
    display: inline-block; background: #1e2535; color: #a0aec0;
    border-radius: 20px; padding: 3px 11px; margin: 2px; font-size: 0.78rem;
}
.pill-green { background: #1a3a2a; color: #2ecc71; }
.pill-red   { background: #3a1a1a; color: #e74c3c; }

/* Cover letter */
.cl-box {
    background: #141824; border: 1px solid #2d3555;
    border-radius: 12px; padding: 1.8rem;
    line-height: 1.9; color: #c8d0e0; font-size: 0.95rem;
    white-space: pre-wrap; font-family: 'Inter', sans-serif;
}

/* Step progress */
.step { display: flex; align-items: center; gap: 0.7rem;
    padding: 0.5rem 0; color: #8892a4; font-size: 0.9rem; }
.step-done { color: #2ecc71; }
.step-active { color: #667eea; font-weight: 600; }

/* Login card */
.login-card {
    max-width: 420px; margin: 4rem auto;
    background: #141824; border: 1px solid #1e2535;
    border-radius: 16px; padding: 2.5rem;
}

/* Stat box */
.stat-box {
    background: #141824; border: 1px solid #1e2535;
    border-radius: 12px; padding: 1rem 1.2rem; text-align: center;
}
.stat-num { font-size: 2rem; font-weight: 800; color: #667eea; }
.stat-lbl { font-size: 0.8rem; color: #8892a4; margin-top: 2px; }
</style>
""", unsafe_allow_html=True)

# ── Session defaults ──────────────────────────────────────────────────────────
DEFAULTS = {
    "user":            None,
    "parsed":          None,
    "matched":         None,
    "rewrite":         None,
    "chat_history":    [],
    "cover_letters":   {},
    "interview_preps": {},
    "job_listings":    SAMPLE_JOBS[:10],
    "using_real_jobs": False,
    "custom_jd":       None,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ══════════════════════════════════════════════════════════════════════════════
# LOGIN GATE
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.user:
    st.markdown("""
    <div class="hero">
        <h1>⚡ ResumeAI</h1>
        <p>The AI career platform that actually tells you <em>why</em> — not just what.</p>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_c, col_r = st.columns([1, 1.2, 1])
    with col_c:
        with st.container():
            st.markdown("### 👋 Get Started")
            name  = st.text_input("Your name", placeholder="Alex Johnson")
            email = st.text_input("Email", placeholder="alex@example.com")
            if st.button("Continue →", type="primary", use_container_width=True):
                if name.strip() and "@" in email:
                    user = upsert_user(name.strip(), email.strip().lower())
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("Please enter a valid name and email.")

        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        c1.markdown("🎯 **Match Scores**\nSee exactly why you fit (or don't)")
        c2.markdown("📝 **Cover Letters**\nClaude writes them live, per job")
        c3.markdown("🎤 **Interview Prep**\nQ&A tailored to your actual gaps")
    st.stop()

user = st.session_state.user

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"### ⚡ ResumeAI")
    st.markdown(f"👤 **{user['name']}** · {user['email']}")
    if st.button("Sign out", use_container_width=True):
        for k in DEFAULTS:
            st.session_state[k] = DEFAULTS[k]
        st.rerun()

    st.markdown("---")
    st.markdown("**📄 Resume**")
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")

    # Saved resumes
    saved = get_resumes(user["email"])
    if saved:
        names = ["— select saved resume —"] + [f"{r['resume_name']} ({r['created_at'][:10]})" for r in saved]
        choice = st.selectbox("Or load saved", names)
        if choice != names[0] and st.session_state.parsed is None:
            idx = names.index(choice) - 1
            st.session_state.parsed = saved[idx]["parsed"]
            st.info("Loaded saved resume!")

    st.markdown("---")
    st.markdown("**🔍 Jobs**")

    jd_mode = st.radio("Job source", ["Browse list", "Paste job description", "Paste job URL"], label_visibility="collapsed")

    if jd_mode == "Browse list":
        q = st.text_input("Search jobs", placeholder="e.g. data analyst intern")

        cat_options = ["Any category"] + list(MUSE_CATEGORIES.keys())
        lvl_options = ["Any level"] + list(MUSE_LEVELS.keys())
        col_cat, col_lvl = st.columns(2)
        with col_cat:
            cat = st.selectbox("Category", cat_options, label_visibility="collapsed")
        with col_lvl:
            lvl = st.selectbox("Level", lvl_options, label_visibility="collapsed")

        num = st.slider("# of jobs", min_value=5, max_value=30, value=15, step=5)

        if st.button("🔍 Search Jobs", use_container_width=True, type="primary"):
            with st.spinner("Fetching jobs from multiple sources..."):
                results = fetch_jobs(
                    query=q,
                    category="" if cat == "Any category" else cat,
                    level=""   if lvl == "Any level"     else lvl,
                    num_results=num,
                )
            if results:
                st.session_state.job_listings    = results
                st.session_state.using_real_jobs = True
                st.session_state.custom_jd       = None
                sources = set(j.get("source","") for j in results)
                st.success(f"✅ {len(results)} jobs from {', '.join(sources)}")
            else:
                st.warning("No results found. Using sample jobs.")

        if st.button("Reset to samples", use_container_width=True):
            st.session_state.job_listings    = SAMPLE_JOBS
            st.session_state.using_real_jobs = False
            st.rerun()

        label = "🌐 Live" if st.session_state.using_real_jobs else f"📦 Sample ({len(SAMPLE_JOBS)} jobs)"
        st.caption(label)
        for j in st.session_state.job_listings[:8]:
            loc = f" · {j['location']}" if j.get("location") else ""
            src = f" [{j.get('source','')}]" if j.get("source") else ""
            st.markdown(f"- **{j['title']}** @ {j['company']}{loc}")

    elif jd_mode == "Paste job description":
        jd_text = st.text_area("Paste job description", height=200,
                               placeholder="Copy + paste the full job description here...")
        jd_title   = st.text_input("Job title", placeholder="e.g. Software Engineer")
        jd_company = st.text_input("Company", placeholder="e.g. Google")
        if st.button("Use This Job", use_container_width=True):
            if jd_text.strip() and jd_title.strip():
                custom = {"title": jd_title, "company": jd_company or "Unknown", "description": jd_text}
                st.session_state.job_listings    = [custom]
                st.session_state.using_real_jobs = False
                st.session_state.custom_jd       = custom
                st.success("✅ Custom job set!")
            else:
                st.error("Paste a description and enter the job title.")

    elif jd_mode == "Paste job URL":
        jd_url     = st.text_input("Job URL", placeholder="https://jobs.company.com/...")
        jd_title_u = st.text_input("Job title", placeholder="e.g. Data Analyst")
        jd_company_u = st.text_input("Company", placeholder="e.g. Meta")
        if st.button("Scrape & Use", use_container_width=True):
            if jd_url.strip():
                with st.spinner("Scraping job page..."):
                    desc = scrape_job_description(jd_url)
                if desc:
                    custom = {"title": jd_title_u or "Role", "company": jd_company_u or "Company",
                              "description": desc, "url": jd_url}
                    st.session_state.job_listings    = [custom]
                    st.session_state.using_real_jobs = False
                    st.session_state.custom_jd       = custom
                    st.success("✅ Job scraped!")
                else:
                    st.error("Couldn't scrape that URL. Try pasting the description manually.")

# ══════════════════════════════════════════════════════════════════════════════
# MAIN — HEADER + ANALYZE
# ══════════════════════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="hero">
    <h1>⚡ ResumeAI</h1>
    <p>Hey <strong>{user['name']}</strong> — upload your resume and get deep AI-powered career intel.</p>
</div>
""", unsafe_allow_html=True)

if uploaded_file is None and st.session_state.parsed is None:
    c1, c2, c3, c4 = st.columns(4)
    items = [
        ("🎯", "Match Scores", "Deep reasoning, not just a %"),
        ("✍️", "Rewrite", "Claude rewrites your bullets"),
        ("📝", "Cover Letters", "Generated live, per job"),
        ("🎤", "Interview Prep", "Tailored to your gaps"),
    ]
    for col, (icon, title, desc) in zip([c1, c2, c3, c4], items):
        col.markdown(f"""<div class="card" style="text-align:center">
            <div style="font-size:1.8rem">{icon}</div>
            <strong>{title}</strong><br>
            <span style="color:#8892a4;font-size:0.82rem">{desc}</span>
        </div>""", unsafe_allow_html=True)
    st.info("👈 Upload your resume PDF to get started.")
    st.stop()

# Analyze button
if uploaded_file:
    if st.button("⚡ Analyze My Resume", type="primary"):
        steps = [
            ("🔍", "Parsing resume"),
            ("🎯", "Scoring job matches"),
            ("✍️", "Generating rewrite suggestions"),
        ]

        with st.status("Running AI analysis...", expanded=True) as status:
            try:
                st.write("🔍 Parsing your resume...")
                parsed, matched, rewrite = run_pipeline(
                    pdf_file=uploaded_file,
                    job_listings=st.session_state.job_listings,
                    target_job_index=0,
                )
                st.write("🎯 Scoring job matches...")
                st.write("✍️ Generating rewrite suggestions...")
                status.update(label="✅ Analysis complete!", state="complete")

                st.session_state.parsed          = parsed
                st.session_state.matched         = matched
                st.session_state.rewrite         = rewrite
                st.session_state.chat_history    = []
                st.session_state.cover_letters   = {}
                st.session_state.interview_preps = {}

                # Auto-save resume
                if uploaded_file:
                    save_resume(user["email"], uploaded_file.name, parsed)

            except ValueError as e:
                status.update(label="❌ Error", state="error")
                st.error(str(e))
                st.stop()
            except Exception as e:
                status.update(label="❌ Error", state="error")
                st.error(f"Something went wrong: {e}")
                st.stop()

if not st.session_state.parsed:
    st.stop()

parsed  = st.session_state.parsed
matched = st.session_state.matched
rewrite = st.session_state.rewrite

# If resume loaded from saved but not yet analyzed, prompt to analyze
if not matched:
    st.info("✅ Resume loaded! Click **⚡ Analyze My Resume** above to match it against jobs.")
    st.stop()

# ── Quick stats ───────────────────────────────────────────────────────────────
top_score = matched[0].get("score", 0) if matched else 0
avg_score = int(sum(j.get("score", 0) for j in matched) / len(matched)) if matched else 0
apps      = get_applications(user["email"])

s1, s2, s3, s4 = st.columns(4)
for col, num, lbl in [
    (s1, f"{top_score}/100", "Top Match Score"),
    (s2, f"{avg_score}/100", "Avg Match Score"),
    (s3, len(matched),       "Jobs Analyzed"),
    (s4, len(apps),          "Applications Tracked"),
]:
    col.markdown(f"""<div class="stat-box">
        <div class="stat-num">{num}</div>
        <div class="stat-lbl">{lbl}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🎯 Matches", "🗂️ Resume", "✍️ Rewrite",
    "📝 Cover Letters", "🎤 Interview Prep", "📋 Tracker"
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — MATCH SCORES
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown("### 🎯 Job Match Scores")
    st.caption(f"{len(matched)} jobs analyzed · sorted by fit")

    for i, job in enumerate(matched):
        score = job.get("score", 0)
        sc    = "score-high" if score >= 70 else "score-mid" if score >= 40 else "score-low"
        badge = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else "  "

        with st.expander(f"{badge} **{job['title']}** @ {job['company']}  —  {score}/100"):
            col_left, col_right = st.columns([2, 3])

            with col_left:
                st.markdown(f'<div class="{sc}" style="font-size:2.2rem;font-weight:800">{score}/100</div>', unsafe_allow_html=True)
                st.progress(score / 100)
                meta = []
                if job.get("salary"):   meta.append(f"💰 {job['salary']}")
                if job.get("location"): meta.append(f"📍 {job['location']}")
                for m in meta:
                    st.caption(m)
                if job.get("url"):
                    st.markdown(f"[View Job Posting →]({job['url']})")

                # Save to tracker
                if st.button(f"➕ Save to Tracker", key=f"save_{i}"):
                    save_application(user["email"], job, score)
                    st.success("Saved!")

            with col_right:
                st.markdown(f"**Why this score:**\n\n{job.get('match_reason', '')}")
                ca, cb = st.columns(2)
                with ca:
                    st.markdown("**✅ Strengths**")
                    for s in job.get("strengths", []):
                        st.markdown(f'<span class="pill pill-green">✓ {s}</span>', unsafe_allow_html=True)
                with cb:
                    st.markdown("**❌ Gaps**")
                    for s in job.get("missing_skills", []):
                        st.markdown(f'<span class="pill pill-red">✗ {s}</span>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — RESUME
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### 🗂️ Your Parsed Resume")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"""<div class="card card-accent">
            <strong>👤 {parsed.get('name','N/A')}</strong><br>
            📧 {parsed.get('email','N/A')}<br>
            📱 {parsed.get('phone','N/A')}
        </div>""", unsafe_allow_html=True)
        st.markdown("**Professional Summary**")
        st.info(parsed.get("summary", ""))

    with col2:
        st.markdown("**🛠️ Skills**")
        pills = " ".join(f'<span class="pill">{s}</span>' for s in parsed.get("skills", []))
        st.markdown(pills, unsafe_allow_html=True)
        st.markdown("<br>**🎓 Education**", unsafe_allow_html=True)
        for edu in parsed.get("education", []):
            st.write(f"• {edu.get('degree','')} — {edu.get('institution','')} ({edu.get('year','')})")

    st.markdown("**💼 Experience**")
    for exp in parsed.get("experience", []):
        with st.expander(f"{exp.get('title','')} @ {exp.get('company','')} · {exp.get('duration','')}"):
            st.write(exp.get("description", ""))

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — REWRITE
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    top = matched[0]
    st.markdown(f"### ✍️ Resume Rewrite — {top['title']} @ {top['company']}")
    st.caption("Tailored to your top match. Side-by-side before/after.")

    st.markdown("**📌 New Summary**")
    st.success(rewrite.get("improved_summary", ""))

    st.markdown("**📝 Bullet Point Rewrites**")
    for item in rewrite.get("improved_bullets", []):
        orig = item.get("original", "")
        with st.expander(f"📎 {orig[:85]}{'...' if len(orig)>85 else ''}"):
            ca, cb = st.columns(2)
            with ca:
                st.markdown("**Before**")
                st.write(orig)
            with cb:
                st.markdown("**✨ After**")
                st.info(item.get("improved", ""))

    ca, cb = st.columns(2)
    with ca:
        st.markdown("**💡 Action Items**")
        for t in rewrite.get("general_tips", []):
            st.write(f"• {t}")
    with cb:
        st.markdown("**🔑 Keywords to Add**")
        pills = " ".join(f'<span class="pill">{k}</span>' for k in rewrite.get("keywords_to_add", []))
        st.markdown(pills, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — COVER LETTERS
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("### 📝 Cover Letter Generator")
    st.caption("Claude writes a tailored letter live — specific to your background, not a template.")

    opts   = [f"{j['title']} @ {j['company']}" for j in matched]
    sel    = st.selectbox("Pick a job:", opts, key="cl_sel")
    idx_cl = opts.index(sel)
    job_cl = matched[idx_cl]

    col_btn, col_regen = st.columns([2, 1])
    with col_btn:
        gen_cl = st.button("✍️ Generate Cover Letter", type="primary", key="gen_cl")
    with col_regen:
        if idx_cl in st.session_state.cover_letters:
            if st.button("🔄 Regenerate", key="regen_cl"):
                st.session_state.cover_letters.pop(idx_cl)
                st.rerun()

    if gen_cl:
        client  = get_client()
        box     = st.empty()
        text    = ""
        for chunk in stream_cover_letter(parsed, job_cl, client):
            text += chunk
            box.markdown(f'<div class="cl-box">{text}▌</div>', unsafe_allow_html=True)
        box.markdown(f'<div class="cl-box">{text}</div>', unsafe_allow_html=True)
        st.session_state.cover_letters[idx_cl] = text

    elif idx_cl in st.session_state.cover_letters:
        st.markdown(f'<div class="cl-box">{st.session_state.cover_letters[idx_cl]}</div>',
                    unsafe_allow_html=True)
        st.download_button(
            "⬇️ Download .txt",
            data=st.session_state.cover_letters[idx_cl],
            file_name=f"cover_letter_{job_cl['company'].lower().replace(' ','_')}.txt",
            mime="text/plain",
        )
    else:
        st.info("Select a job and click **Generate Cover Letter**.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — INTERVIEW PREP
# ══════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown("### 🎤 Interview Prep")
    st.caption("Questions + model answers based on YOUR gaps — not generic advice.")

    opts_iv = [f"{j['title']} @ {j['company']}" for j in matched]
    sel_iv  = st.selectbox("Pick a job:", opts_iv, key="iv_sel")
    idx_iv  = opts_iv.index(sel_iv)
    job_iv  = matched[idx_iv]

    if st.button("🎯 Generate Interview Prep", type="primary", key="gen_iv"):
        with st.spinner("Building your personalized prep kit..."):
            prep = generate_interview_prep(parsed, job_iv, get_client())
            st.session_state.interview_preps[idx_iv] = prep

    prep = st.session_state.interview_preps.get(idx_iv)
    if prep:
        st.markdown("### 🎙️ Your 60-Second Pitch")
        st.success(prep.get("opening_pitch", ""))

        st.markdown("### ⚡ Role-Specific Tips")
        tips = prep.get("quick_tips", [])
        tc1, tc2 = st.columns(2)
        for i, t in enumerate(tips):
            (tc1 if i % 2 == 0 else tc2).markdown(f"• {t}")

        for title, key in [
            ("🧠 Behavioral Questions", "behavioral_questions"),
            ("💻 Technical Questions",  "technical_questions"),
            ("⚠️ Addressing Your Gaps", "gap_questions"),
        ]:
            st.markdown(f"### {title}")
            for item in prep.get(key, []):
                with st.expander(f"❓ {item['question']}"):
                    st.markdown("**Model Answer:**")
                    st.info(item["answer"])
                    st.caption(f"💡 {item.get('tip','')}")
    else:
        st.info("Select a job and click **Generate Interview Prep**.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 6 — APPLICATION TRACKER
# ══════════════════════════════════════════════════════════════════════════════
with tab6:
    st.markdown("### 📋 Application Tracker")
    st.caption("Track every job from saved → applied → interview → offer. Persists across sessions.")

    apps = get_applications(user["email"])

    STATUS_ORDER  = ["saved", "applied", "interview", "offer", "rejected"]
    STATUS_LABELS = {
        "saved":     "💾 Saved",
        "applied":   "📤 Applied",
        "interview": "🎤 Interview",
        "offer":     "🎉 Offer",
        "rejected":  "❌ Rejected",
    }
    STATUS_COLORS = {
        "saved":     "#667eea",
        "applied":   "#f39c12",
        "interview": "#9b59b6",
        "offer":     "#2ecc71",
        "rejected":  "#e74c3c",
    }

    if not apps:
        st.info("No applications tracked yet. Go to **🎯 Matches** and click **➕ Save to Tracker** on any job.")
    else:
        # Summary row
        sc1, sc2, sc3, sc4, sc5 = st.columns(5)
        for col, status in zip([sc1, sc2, sc3, sc4, sc5], STATUS_ORDER):
            count = sum(1 for a in apps if a["status"] == status)
            col.markdown(f"""<div class="stat-box">
                <div class="stat-num" style="color:{STATUS_COLORS[status]}">{count}</div>
                <div class="stat-lbl">{STATUS_LABELS[status]}</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Kanban view
        cols = st.columns(5)
        for col, status in zip(cols, STATUS_ORDER):
            with col:
                color = STATUS_COLORS[status]
                st.markdown(f'<div class="kanban-title" style="color:{color}">{STATUS_LABELS[status]}</div>',
                            unsafe_allow_html=True)
                bucket = [a for a in apps if a["status"] == status]
                for app in bucket:
                    with st.container():
                        st.markdown(f"""<div class="kanban-card">
                            <strong style="font-size:0.85rem">{app['job_title']}</strong><br>
                            <span style="color:#8892a4;font-size:0.78rem">{app['company']}</span><br>
                            <span style="color:{color};font-size:0.75rem">● {app['match_score']}/100 match</span>
                        </div>""", unsafe_allow_html=True)

                        # Move buttons
                        next_statuses = [s for s in STATUS_ORDER if s != status]
                        new_status = st.selectbox(
                            "Move to", ["— move —"] + [STATUS_LABELS[s] for s in next_statuses],
                            key=f"mv_{app['id']}", label_visibility="collapsed"
                        )
                        if new_status != "— move —":
                            real = next_statuses[[STATUS_LABELS[s] for s in next_statuses].index(new_status)]
                            update_application_status(app["id"], real)
                            st.rerun()

                        # Notes
                        notes = st.text_input("Notes", value=app.get("notes",""),
                                              key=f"note_{app['id']}", label_visibility="collapsed",
                                              placeholder="Add notes...")
                        if notes != app.get("notes",""):
                            update_application_status(app["id"], app["status"], notes)

                        if app.get("job_url"):
                            st.markdown(f"[Apply →]({app['job_url']})")

                        if st.button("🗑️", key=f"del_{app['id']}", help="Remove"):
                            delete_application(app["id"])
                            st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# CAREER CHAT — pinned at bottom
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("## 💬 Career Chat")
st.caption("Ask anything — scores, cover letters, gaps, career strategy. Claude has full context of your entire session.")

scores_ctx = "\n".join(
    f"- {j['title']} @ {j['company']}: {j.get('score',0)}/100 "
    f"| strengths: {j.get('strengths',[])} | gaps: {j.get('missing_skills',[])}"
    for j in matched
)
cl_ctx = "\n\n".join(
    f"Cover letter for {matched[i]['title']} @ {matched[i]['company']}:\n{txt}"
    for i, txt in st.session_state.cover_letters.items()
)
iv_ctx = ", ".join(
    f"{matched[i]['title']} @ {matched[i]['company']}"
    for i in st.session_state.interview_preps
) or "none yet"

tracker_ctx = "\n".join(
    f"- {a['job_title']} @ {a['company']}: {a['status']}"
    for a in get_applications(user["email"])
) or "none yet"

system_ctx = f"""You are an elite career advisor. You have complete context of this user's job search.

User: {user['name']} ({user['email']})
Skills: {', '.join(parsed.get('skills', []))}
Experience: {json.dumps(parsed.get('experience', []))}
Education: {json.dumps(parsed.get('education', []))}

Job Match Scores:
{scores_ctx}

Full match data: {json.dumps(matched, indent=2)}

Cover letters generated: {cl_ctx or 'none yet'}
Interview prep generated for: {iv_ctx}

Application tracker:
{tracker_ctx}

Your job:
- Be direct, specific, and personalized. Reference their actual background.
- Explain scores with nuance — not just "you're missing X"
- Give concrete next steps
- Be honest about weak fits, enthusiastic about strong ones
- Never give generic career advice — tie everything to their specific resume and jobs
- If they ask about improving a score, give a specific 30/60/90 day plan"""

for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

question = st.chat_input("Ask anything... 'Why did I score 45 for Google?' · 'Which job first?' · 'How do I get to 80+ for Meta?'")

if question:
    st.session_state.chat_history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    messages = [{"role": m["role"], "content": m["content"]} for m in st.session_state.chat_history]

    with st.chat_message("assistant"):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        client  = anthropic.Anthropic(api_key=api_key)
        with client.messages.stream(
            model="claude-opus-4-6",
            max_tokens=1024,
            system=system_ctx,
            messages=messages,
        ) as stream:
            reply = st.write_stream(t for t in stream.text_stream)

    st.session_state.chat_history.append({"role": "assistant", "content": reply})
