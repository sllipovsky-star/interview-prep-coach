"""Startup Founder Research: type a startup idea, get a detailed research report.

Everything lives in this one file:
  1. settings and keys
  2. two helper functions: search_web() and ask_ai()
  3. build_report(): one AI call per section, then a summary
  4. the Streamlit screen
"""
import os
import time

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
    ("Market size and trends",
     "How big is this market, how fast is it growing, and what trends matter?",
     "{idea} market size growth trends"),
    ("Customers and their problems",
     "Who exactly are the first customers, and what problem do they feel every day?",
     "{idea} target customers pain points"),
    ("Competitors",
     "Who are the main competitors or alternatives? Show a table: name, what they do, price, weakness.",
     "{idea} competitors alternatives pricing"),
    ("Business model and pricing",
     "How can this startup make money? Suggest a price and a simple revenue estimate.",
     "{idea} business model pricing revenue"),
    ("Risks",
     "What are the five biggest risks (market, money, rules, tech, people) and how to reduce each?",
     "{idea} startup risks challenges regulations"),
    ("Go-to-market and first 30 days",
     "How to win the first 10 customers? Give a week-by-week plan for the first 30 days.",
     "{idea} go to market strategy early customers"),
]

SYSTEM_PROMPT = (
    "You are a sharp startup analyst helping a first-time founder. "
    "Write clear, specific markdown with short paragraphs, bullets and tables. "
    "Use simple words. If you are not sure about a number, say it is an estimate."
)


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
            return response.choices[0].message.content
        except RateLimitError:
            time.sleep(20)
    return "_The AI is busy right now. Please try again in a minute._"


# ---------------------------------------------------------------- 3. build the report
def build_report(idea, where, on_step):
    """Write each section, then the summary. on_step(title, text) shows progress."""
    parts = {}
    all_sources = []
    for title, task, search in SECTIONS:
        found, sources = search_web(search.format(idea=idea))
        all_sources += sources
        prompt = (
            f"Startup idea: {idea}\nWhere: {where or 'not specified'}\n\n"
            f"Section: {title}\nTask: {task}\n\n"
            + (f"Web search results (use them, and mention the source names):\n{found}\n" if found else
               "No web results are available. Use your own knowledge.\n")
            + "\nWrite only this section, about 200 to 300 words. "
            "Start directly with the content: no heading, no title, no word count."
        )
        parts[title] = ask_ai(prompt)
        on_step(title, parts[title])

    joined = "\n\n".join(f"## {t}\n{text}" for t, text in parts.items())
    summary = ask_ai(
        f"Startup idea: {idea}\n\nHere is the research:\n{joined}\n\n"
        "Write an executive summary (under 150 words), then a clear verdict: "
        "Go, Maybe or Stop, with three reasons. "
        "Start directly with the content: no heading, no word count.",
        max_tokens=900,
    )
    on_step("Executive summary", summary)

    report = f"# Startup research: {idea}\n\n## Executive summary\n{summary}\n\n{joined}\n"
    if all_sources:
        report += "\n## Sources\n" + "\n".join(f"- [{t}]({u})" for t, u in dict.fromkeys(all_sources))
    return report


# ---------------------------------------------------------------- 4. the screen
st.set_page_config(page_title="Startup Founder Research", page_icon="🚀", layout="wide")
st.title("🚀 Startup Founder Research")
st.caption("Type a startup idea. Get a detailed report: market, customers, competitors, money, risks and a 30-day plan.")

if not GROQ_API_KEY:
    st.error("GROQ_API_KEY is missing. Copy .env.example to .env, add your key, and restart the app.")
    st.stop()

if not TAVILY_API_KEY:
    st.info("No TAVILY_API_KEY found, so the report uses the AI's own knowledge. Add a Tavily key to .env for live web search.")

idea = st.text_area("Your startup idea", placeholder="Example: a mobile app that delivers fresh home-cooked tiffin to office workers")
where = st.text_input("Where? (city or country, optional)", placeholder="Example: Pune, India")

if st.button("Research my idea", type="primary", disabled=not idea.strip()):
    with st.status("Researching... this takes about a minute", expanded=True) as status:
        def on_step(title, text):
            st.write(f"✅ {title}")

        report = build_report(idea.strip(), where.strip(), on_step)
        status.update(label="Report ready", state="complete")
    st.session_state["report"] = report

if "report" in st.session_state:
    st.divider()
    st.markdown(st.session_state["report"])
    st.download_button("Download report (.md)", st.session_state["report"], file_name="startup-report.md")
