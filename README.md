<p><a href="https://hassanshahzad.site/">
<picture>
<source media="(max-width: 640px)" srcset="assets/hero-narrow.svg">
<img src="assets/hero.svg" width="100%" alt="Muhammad Hassan Shahzad, AI and Automation Engineer, Karachi, Pakistan. The artwork is a wind rose of Lahore made of dots, each dot 20 hours of wind.">
</picture>
</a></p>

I build AI systems that keep working after the demo: agents on a schedule, retrieval over real documents, and automations that finish the job by sending the email. I'm looking for AI, backend and software engineering roles.

<a href="https://hassanshahzad.site/"><img src="assets/btn-portfolio.svg" height="44" alt="Portfolio"></a>
<a href="https://www.linkedin.com/in/muhammad-hassan-shahzad-182439388"><img src="assets/btn-linkedin.svg" height="44" alt="LinkedIn"></a>
<a href="mailto:muhammadhassanshahzad22@gmail.com"><img src="assets/btn-email.svg" height="44" alt="Email me"></a>

## AgentWeather

A weather and air-quality forecaster for Lahore that runs itself. Every hour it pulls fresh data, then LangGraph agents forecast the next 24 hours, raise alerts and check for drift. A fourth agent writes the daily weather report. It retrains daily, and a new model goes live only if it beats the current one.

<p><a href="https://github.com/Hassan-Shahzad2/agentweather">
<picture>
<source media="(max-width: 640px)" srcset="assets/agentweather-narrow.svg">
<img src="assets/agentweather.svg" width="100%" alt="An hourly run of agents: Forecast, Alert, Drift, then Weather report daily or on a new alert. Error reduction against a naive forecast on test months: rain probability 41%, rainfall 25%, air quality 22%, wind speed 22%, wind direction 16%, UV index 14%, humidity 9%, temperature 6%.">
</picture>
</a></p>

**[Live dashboard](https://agentweather-m-hassan.streamlit.app/)** · **[Code](https://github.com/Hassan-Shahzad2/agentweather)** · **[Hourly runs](https://github.com/Hassan-Shahzad2/agentweather/actions)** · **[Full report, including what it gets wrong](https://github.com/Hassan-Shahzad2/agentweather/blob/main/docs/REPORT.md)**

Python, PyTorch, scikit-learn, LangGraph, Hopsworks, Streamlit, GitHub Actions. Built in the 10Pearls SHINE internship.

## More things I've built

<a href="https://github.com/Hassan-Shahzad2/probe-app"><img src="assets/art-probe.svg" width="370" align="left" alt="Dots forming a voice waveform"></a>

### Probe

An AI that runs a voice interview by itself. It asks questions drawn from the candidate's own CV, transcribes and scores the answers, and gives recruiters a ranked shortlist.

Next.js, n8n, OpenAI, Whisper, Pinecone, Supabase<br>
**[Live](https://probe-app-pi.vercel.app)** · **[Code](https://github.com/Hassan-Shahzad2/probe-app)**

<br clear="all"><br>

<a href="https://github.com/Hassan-Shahzad2/Resume_Validator"><img src="assets/art-resume.svg" width="370" align="left" alt="Three resumes made of dots being scanned"></a>

### AI HR Resume Screening

Candidates upload a PDF. The system reads it, scores it against the job, stores the result and emails a personal reply. HR tracks everyone in a separate dashboard.

React, n8n, Groq, Supabase, Gmail API<br>
**[Live](https://resume-validator-0wgp.onrender.com/)** · **[Candidate portal code](https://github.com/Hassan-Shahzad2/Resume_Validator)** · **[HR dashboard code](https://github.com/Hassan-Shahzad2/Admin_HR)**

<br clear="all"><br>

<a href="https://github.com/Hassan-Shahzad2/Job_Helper"><img src="assets/art-careerpulse.svg" width="370" align="left" alt="A pulse line made of dots"></a>

### CareerPulse AI

Paste a resume and a job description. Get an ATS match score, a tailored CV with the changes highlighted, or a set of interview questions.

Next.js, TypeScript, n8n, OpenAI, Supabase<br>
**[Code](https://github.com/Hassan-Shahzad2/Job_Helper)**

<br clear="all"><br>

<a href="https://github.com/Hassan-Shahzad2/Soc_Security"><img src="assets/art-soc.svg" width="370" align="left" alt="A cloud of dots with one point linked to its nearest neighbours"></a>

### AI SOC Memory System

A memory for security teams. Past incident reports become vectors, so when a similar alert fires, the old investigation comes back with it.

React, n8n, OpenAI embeddings, Pinecone, Flask, Supabase<br>
**[Code](https://github.com/Hassan-Shahzad2/Soc_Security)** (ingestion console)

<br clear="all"><br>

### Smaller builds

| Project | What it does | Built with |
| :-- | :-- | :-- |
| [CryptoShield](https://github.com/Hassan-Shahzad2/crypto-detector-new) | Checks Ethereum and Bitcoin wallets for signs of fraud | Python, Flask, Groq |
| [Degree Validator](https://github.com/Hassan-Shahzad2/Blockchain-Degree-Validator) | Issues and verifies degrees on a simulated private blockchain | Python, Flask, SQLite |
| [Feedback Autoreply](https://github.com/Hassan-Shahzad2/Feedback_responser) | Writes and emails a personal reply to every piece of feedback | React, n8n, Groq |
| [Nova](https://github.com/Hassan-Shahzad2/AI_Agent) | Streaming AI chat that keeps its API key on the server | NestJS, Gemini |
| [Sky & Salah](https://github.com/Hassan-Shahzad2/Weather_Forecast_Pro) ([live](https://weather-forecast-pro.onrender.com/)) | Weather and prayer times under a sky that matches the real one | React, TypeScript |
| [Tic Tac Toe AI](https://github.com/Hassan-Shahzad2/tic-tac-toe) | Hard mode is full minimax with alpha-beta pruning | React, TypeScript |
| [VYPER](https://github.com/Hassan-Shahzad2/SnakeNostalgia) ([play](https://snakenostalgia.onrender.com)) | Nokia-style Snake, keypad included | Plain HTML and JavaScript |

## What I work with

| | Tools | Used in |
| :-- | :-- | :-- |
| **Agents and LLMs** | LangGraph, OpenAI, Groq, Gemini | AgentWeather, Probe, Resume Screening, Nova |
| **Retrieval** | Pinecone, OpenAI embeddings | Probe, SOC Memory |
| **Machine learning** | PyTorch, scikit-learn, statsmodels, SHAP, Hopsworks | AgentWeather |
| **Automation** | n8n, GitHub Actions, webhooks, Gmail API | Probe, Resume Screening, CareerPulse, AgentWeather |
| **Backend and data** | Python, Flask, NestJS, Supabase, PostgreSQL | CryptoShield, Degree Validator, Nova, Probe |
| **Frontend** | React, Next.js, TypeScript, Tailwind CSS, Streamlit | Most of the above |

Also Java and C.

## Training

- **10Pearls SHINE Internship**, Cohort 10. Built AgentWeather.
- **AI Engineering & Automation**, The Techzeen, 4-week internship. Built Probe. Certificate TTZ-PNQKGH.
- **BS Computer Science**, Iqra University
- **Generative AI Certification**, Higher Education Commission (HEC), Pakistan
- **Google AI Professional Certificate** and **Google AI Essentials Specialization**, Coursera
- **Data Analysis Track**: Advanced Excel, Python for Data Analysis, SQL

<sub>The artwork on this page is drawn by <a href="scripts/build_assets.py">a Python script</a>. The wind rose uses 26,952 hours of AgentWeather data, August 2022 to August 2025.</sub>
