"""Interview Prep Coach: type a job role, and company to get a personalized interview prep plan.

Everything lives in this one file:
  1. settings and keys
  2. two helper functions: search_web() and ask_ai()
  3. build_report(): one AI call per section, then a summary
  4. the Streamlit screen
"""
import os
import re
import time
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from groq import Groq, RateLimitError

# ---------------------------------------------------------------- 1. settings and keys
load_dotenv()  # reads the .env file and puts the keys into os.environ

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")  # optional
MODEL = "openai/gpt-oss-120b"

# Each section: (title, what to write, what to search for)
SECTIONS = [
    ("About the Company",
     "What does the company do? What is their history? What are their products and services? Give a concise overview.",
     "{company} company history products services"),
    ("Skills Needed",
     "What are the key skills required for this role? List them with brief descriptions.",
     "{role} required skills job description"),
    ("Likely Interview Questions",
     "What are the most likely questions you'll be asked in the interview? Prepare concise answers.",
     "{role} {company} common interview questions"),
    ("How to Answer Interview Questions Well",
     "How can you answer interview questions effectively? Suggest strategies and examples.",
     "{idea} best practices for answering interview questions"),
    ("Project Talking Points",
     "What are three strong success stories and three challenge stories a candidate should prepare? How should they describe overcoming each challenge and why they succeeded? Give interview-ready talking points.",
     "{role} interview talking points STAR examples"),
    ("30-Day Prep Plan",
     "How can you prepare to succeed in the interview? Give a week-by-week plan for the next 30 days.",
     "{role} {company} interview prep plan 30 days"),
]

SYSTEM_PROMPT = (
    "You are a strategic career coach. You specialize in preparing candidates for industry-specific interviews. "
    "Write clear, specific markdown with short paragraphs, bullets and tables. "
    "Use simple words. If you are not sure about a number, say it is an estimate. "
    "Never use bracketed citation tags like 【...】; mention a source name naturally in a sentence instead."
)


CITATION_TAG = re.compile(r"[ \t]*【[^】]*】")


def strip_citations(text):
    """Remove inline source/citation tags such as 【Infuse】 from AI output."""
    text = CITATION_TAG.sub("", text or "")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ---------------------------------------------------------------- 2. helper functions
def search_web(query):
    """Return (text, sources). Without a Tavily key we skip the search."""
    if not TAVILY_API_KEY:
        return "", []
    from tavily import TavilyClient

    results = TavilyClient(api_key=TAVILY_API_KEY).search(query, max_results=4)["results"]
    text = "\n".join(f"- {r['title']}: {r['content'][:400]}" for r in results)
    sources = [(r["title"], r["url"]) for r in results]
    return text, sources


def ask_ai(prompt, max_tokens=1800):
    """One call to the AI. If Groq says 'too many requests', wait and try again."""
    client = Groq(api_key=GROQ_API_KEY)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]
    for attempt in range(4):
        try:
            response = client.chat.completions.create(
                model=MODEL, messages=messages, max_tokens=max_tokens,
                temperature=0.4, reasoning_effort="low",
            )
            return strip_citations(response.choices[0].message.content)
        except RateLimitError:
            time.sleep(20)
    return "_The AI is busy right now. Please try again in a minute._"


# ---------------------------------------------------------------- 3. build the report
def build_report(idea, where, company, on_step):
    """Write each section, then the example response. on_step(title, text) shows progress."""
    role = (where or "").strip()
    company_name = (company or "").strip()
    search_values = {
        "idea": idea,
        "role": role or "the role",
        "company": company_name,
    }

    parts = {}
    all_sources = []
    for title, task, search in SECTIONS:
        found, sources = search_web(search.format(**search_values))
        all_sources += sources
        prompt = (
            f"Interview Prep: {idea}\nJob role: {role or 'not specified'}\n"
            f"Company: {company_name or 'not specified'}\n\n"
            f"Section: {title}\nTask: {task}\n\n"
            + (f"Web search results (use them, and mention the source names):\n{found}\n" if found else
               "No web results are available. Use your own knowledge.\n")
            + "\nWrite only this section, about 200 to 300 words. "
            "Mention a source name naturally if useful, but do not add citation tags, footnote numbers, "
            "or bracketed labels such as 【...】. "
            "Start directly with the content: no heading, no title, no word count."
        )
        parts[title] = ask_ai(prompt)
        on_step(title, parts[title])

    joined = "\n\n".join(f"## {t}\n{text}" for t, text in parts.items())
    summary = ask_ai(
        f"Interview Prep: {idea}\nJob role: {role or 'not specified'}\n"
        f"Company: {company_name or 'not specified'}\n\nHere is the research:\n{joined}\n\n"
        "Write an example response to the interview question (under 150 words), then a clear readiness verdict: "
        "Ready, Almost Ready or Needs Practice, with three reasons. "
        "Start directly with the content: no heading, no word count.",
        max_tokens=900,
    )
    on_step("Example Response", summary)

    context = f"**Job role:** {role or 'Not specified'} · **Company:** {company_name or 'Not specified'}\n\n"
    report = f"# Interview Prep: {idea}\n\n{context}## Example Response\n{summary}\n\n{joined}\n"
    if all_sources:
        report += "\n## Sources\n" + "\n".join(f"- [{t}]({u})" for t, u in dict.fromkeys(all_sources))
    return report


# ---------------------------------------------------------------- 4. the screen
st.set_page_config(page_title="Interview Prep Coach", page_icon="🧑‍🏫", layout="wide")

# Load the interview-prep theme (kept in style.css so it is easy to tweak).
css_file = Path(__file__).with_name("style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

st.markdown(
    """
    <section class="hero">
      <div class="hero-copy">
        <p class="eyebrow">AI-powered interview preparation</p>
        <h1>Walk in <span class="highlight">ready.</span></h1>
        <p class="hero-sub">Turn one question into a focused plan: role and company
        context, likely questions, stronger answers, and a 30-day practice path.</p>
        <div class="hero-chips">
          <span class="chip"><span class="chip-dot"></span>Role insights</span>
          <span class="chip"><span class="chip-dot"></span>Likely questions</span>
          <span class="chip"><span class="chip-dot"></span>30-day plan</span>
        </div>
      </div>
      <div class="hero-visual" aria-hidden="true">
        <div class="prep-card">
          <div class="prep-top">
            <span class="prep-brand"><span class="prep-mark"></span> Prep plan</span>
            <span class="prep-badge">Personalized</span>
          </div>
          <p class="prep-question">“Tell me about a time you had to influence a difficult stakeholder.”</p>
          <div class="answer-block">
            <span class="answer-label">Situation</span>
            <span class="answer-line w-90"></span>
            <span class="answer-line w-75"></span>
          </div>
          <div class="answer-block">
            <span class="answer-label">Action</span>
            <span class="answer-line w-100"></span>
            <span class="answer-line w-65"></span>
          </div>
          <div class="answer-block">
            <span class="answer-label">Result</span>
            <span class="answer-line w-80"></span>
          </div>
          <div class="prep-footer">
            <span class="prep-tag">STAR method</span>
            <span class="prep-tag">2 min answer</span>
          </div>
        </div>
        <div class="floating-note"><span class="note-icon">✓</span> Ready to practice</div>
      </div>
    </section>
    """,
    unsafe_allow_html=True,
)

if not GROQ_API_KEY:
    st.error("GROQ_API_KEY is missing. Copy .env.example to .env, add your key, and restart the app.")
    st.stop()

if not TAVILY_API_KEY:
    st.info("No TAVILY_API_KEY found, so the report uses the AI's own knowledge. Add a Tavily key to .env for live web search.")

with st.container(key="planner", border=True):
    st.markdown('<p class="form-kicker">Build your prep plan</p>', unsafe_allow_html=True)
    idea = st.text_area("Your interview question or scenario", placeholder="Example: Tell me about a time you had to work with a difficult team member.")
    role_col, company_col = st.columns(2)
    with role_col:
        where = st.text_input("Job role", placeholder="Example: Software Engineer")
    with company_col:
        company = st.text_input("Company", placeholder="Example: Tech Corp")

    if st.button("Prepare me for my interview", type="primary", disabled=not idea.strip()):
        with st.status("Building your prep plan... this takes about a minute", expanded=True) as status:
            def on_step(title, text):
                st.write(f"✅ {title}")

            report = build_report(idea.strip(), where.strip(), company.strip(), on_step)
            status.update(label="Your prep plan is ready", state="complete")
        st.session_state["report"] = report

if "report" in st.session_state:
    st.divider()
    with st.container(key="report", border=True):
        st.markdown('<p class="report-kicker">Your prep plan</p>', unsafe_allow_html=True)
        st.markdown(st.session_state["report"])
        st.download_button("Download report (.md)", st.session_state["report"], file_name="interview-prep-report.md")
