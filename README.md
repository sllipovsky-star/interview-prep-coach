# Startup Founder Research 🚀

Type a startup idea. Get a detailed research report: market, customers, competitors, business model, risks and a 30-day plan. Built with Streamlit and Groq. The whole app is one file: `app.py`.

## What you need first

| Thing | Notes |
|---|---|
| **Python 3.13** | Check with `python3 --version` (Mac) or `python --version` (Windows). Python 3.11 or newer also works. |
| **VS Code** | Where you open this folder and use the terminal. |
| **A free Groq key** | Get it at https://console.groq.com/keys. Required. |
| **A free Tavily key** | Get it at https://app.tavily.com. Optional: it adds live web search. |

Never share your keys with anyone, and never paste them into `app.py`.

## Run it on your computer

Pick **your** system below. Do the steps in order. All commands go in the terminal, **inside this project folder**.

> **Open the terminal in the right place:** in VS Code, choose *File → Open Folder*, pick `startup-founder-research`, then *Terminal → New Terminal*. The terminal starts inside the folder.

---

### 🍎 Mac

**1. Install uv** (a fast Python tool). Skip if `uv --version` already works.
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
Then **close the terminal and open a new one**.

**2. Create the virtual environment** (a private box of packages for this project):
```bash
uv venv --python 3.13
```

**3. Activate it.** Do this every time you open a new terminal. Your prompt will start with `(.venv)`:
```bash
source .venv/bin/activate
```

**4. Install the packages:**
```bash
uv pip install -r requirements.txt
```

**5. Add your keys.** Copy the template, then open `.env` in VS Code:
```bash
cp .env.example .env
```
Paste your Groq key right after `GROQ_API_KEY=`. No spaces and no quotes. Save the file.

> `.env` starts with a dot, so Finder hides it. Open it from the VS Code file list on the left.

**6. Run the app:**
```bash
streamlit run app.py
```
Your browser opens the app. If it asks for an email, press **Enter** to skip.

**To stop the app:** click the terminal and press **Ctrl + C**.
**Next time:** open the folder, open a terminal, run `source .venv/bin/activate`, then `streamlit run app.py`.

---

### 🪟 Windows

Use **PowerShell** (the VS Code terminal opens it by default).

**1. Install uv** (a fast Python tool). Skip if `uv --version` already works.
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
Then **close the terminal and open a new one**.

**2. Create the virtual environment** (a private box of packages for this project):
```powershell
uv venv --python 3.13
```

**3. Activate it.** Do this every time you open a new terminal. Your prompt will start with `(.venv)`:
```powershell
.venv\Scripts\activate
```
> If PowerShell says **"running scripts is disabled"**, run this once, press **Y**, then activate again:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

**4. Install the packages:**
```powershell
uv pip install -r requirements.txt
```

**5. Add your keys.** Copy the template, then open `.env` in VS Code:
```powershell
copy .env.example .env
```
Paste your Groq key right after `GROQ_API_KEY=`. No spaces and no quotes. Save the file.

> Make sure the file is called exactly `.env` and not `.env.txt`.

**6. Run the app:**
```powershell
streamlit run app.py
```
Your browser opens the app. If it asks for an email, press **Enter** to skip.

**To stop the app:** click the terminal and press **Ctrl + C**.
**Next time:** open the folder, open a terminal, run `.venv\Scripts\activate`, then `streamlit run app.py`.

---

## Using the app

1. Type your **startup idea** in the big box.
2. Optionally add a **place** (city or country).
3. Click **Research my idea**. The report builds in about a minute.
4. Read it on screen, or click **Download report (.md)**.

No Tavily key? You will see a blue note and the report uses the AI's own knowledge. Add a Tavily key to `.env` for live web search.

## If something goes wrong

| Problem | Fix |
|---|---|
| `uv: command not found` / "not recognised" | Close the terminal and open a new one after installing uv. |
| `streamlit: command not found` | You forgot to activate the environment (step 3), or the install (step 4) did not finish. |
| Prompt does not start with `(.venv)` | Run the activate command again from step 3. |
| "GROQ_API_KEY is missing" | `.env` is missing, saved in the wrong folder, or the key is not right after `GROQ_API_KEY=`. Save it and restart the app. |
| "Too many requests" / the AI is busy | The free tier has a limit. The app waits 20 seconds and retries by itself. If it still fails, wait a minute. |
| It uses the wrong Python | Delete the `.venv` folder and redo steps 2 to 4. Step 2 asks for Python 3.13. |

## What each file does

| File | Job |
|---|---|
| `app.py` | The whole app: settings, two helper functions, the report builder, the screen |
| `requirements.txt` | The list of packages to install |
| `.env` | Your secret keys (you create it; it is never shared) |
| `.env.example` | A blank template for `.env` |
| `.gitignore` | Tells Git to ignore `.env` and `.venv` |
| `sample-report.md` | An example of a finished report |

## Make it your own

You do not need to rewrite the app. To build a different idea (a trip planner, a study plan, interview prep), change only these in `app.py`:

1. `SYSTEM_PROMPT`: who the AI should be.
2. `SECTIONS`: the list of sections to write (title, what to write, what to search for).
3. The input boxes near the bottom (`st.text_area` and `st.text_input`) and their labels.

Tip: you can ask an AI coding tool such as OpenCode to make these changes, then read the result and run the app again.

## Keep keys safe

`.env` is listed in `.gitignore`, so Git will not upload it. Never paste a key into `app.py`, a screenshot or a chat. If a key leaks, delete it on the provider's website and make a new one.
