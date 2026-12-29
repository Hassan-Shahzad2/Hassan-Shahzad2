<p><a href="https://hassanshahzad.site/">
<picture>
<source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/hero-narrow-night.svg">
<source media="(max-width: 640px)" srcset="assets/hero-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/hero-night.svg">
<img src="assets/hero.svg" width="100%" alt="Muhammad Hassan Shahzad, AI Systems Developer. I build agents and automations in n8n. An animated n8n workflow: a webhook feeds an AI agent, OpenAI, memory and Pinecone plug into it, Supabase logs the chat, and a switch sends the answer by Gmail or as a reply.">
</picture>
</a></p>

I'm an AI Systems Developer in Karachi. I design agents, retrieval and automations in n8n, then keep improving them as I learn what breaks. I'm studying Computer Science and I'm open to internships and entry-level AI and automation roles.

<a href="https://hassanshahzad.site/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-portfolio-night.svg"><img src="assets/btn-portfolio.svg" height="44" alt="Portfolio"></picture></a>
<a href="https://hassanshahzad.site/Muhammad_Hassan_Shahzad_CV.pdf"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-cv-night.svg"><img src="assets/btn-cv.svg" height="44" alt="CV"></picture></a>
<a href="https://www.linkedin.com/in/muhammad-hassan-shahzad-182439388"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-linkedin-night.svg"><img src="assets/btn-linkedin.svg" height="44" alt="LinkedIn"></picture></a>
<a href="mailto:contact.hassanshahzad@gmail.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-email-night.svg"><img src="assets/btn-email.svg" height="44" alt="Email me"></picture></a>

The workflow above is real. It's the agent behind my **University Counselor**, which answers admission questions from the university's own PDFs and emails the answer if you ask. **[How it works](https://hassanshahzad.site/work/production-rag)** · **[n8n workflow and code](https://github.com/Hassan-Shahzad2/Info_Holder)**

## Probe, an AI that runs the first interview

Upload a CV and talk to it. Probe asks questions about your own projects, scores each answer and gives recruiters a ranked shortlist. I built it as nine n8n workflows, each with one job, and kept refining them over the months. This is the one that handles a single answer:

<p><a href="https://hassanshahzad.site/work/interview-screener">
<picture>
<source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/probe-narrow-night.svg">
<source media="(max-width: 640px)" srcset="assets/probe-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/probe-night.svg">
<img src="assets/probe.svg" width="100%" alt="One interview turn in n8n: a webhook receives the answer, Supabase gets the session, Pinecone finds CV details, OpenAI scores it and writes the next question, Supabase saves the turn, and Probe responds. It repeats for every answer.">
</picture>
</a></p>

**[Try it live](https://probe-app-pi.vercel.app)** · **[Case study](https://hassanshahzad.site/work/interview-screener)** · **[n8n workflows](https://github.com/Hassan-Shahzad2/probe-app/tree/main/n8n)** · **[Code](https://github.com/Hassan-Shahzad2/probe-app)**

## More n8n automations

<a href="https://github.com/Hassan-Shahzad2/Resume_Validator"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/art-resume-night.svg"><img src="assets/art-resume.svg" width="370" align="left" alt="Three resumes are scanned and one is picked"></picture></a>

### AI HR Resume Screening

Candidates upload a PDF. The workflow reads it, scores it against the job, saves the result and emails a personal reply. HR tracks everyone in a dashboard.

n8n, Groq, Supabase, Gmail API, React<br>
**[Live](https://resume-validator-0wgp.onrender.com/)** · **[Code](https://github.com/Hassan-Shahzad2/Resume_Validator)** · **[HR dashboard](https://github.com/Hassan-Shahzad2/Admin_HR)**

<br clear="all"><br>

<a href="https://github.com/Hassan-Shahzad2/Soc_Security"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/art-soc-night.svg"><img src="assets/art-soc.svg" width="370" align="left" alt="A new incident linking to its nearest past cases"></picture></a>

### AI SOC Memory System

A memory for security teams. Past incident reports become vectors, so when a similar alert fires, the old investigation comes back with it.

n8n, OpenAI embeddings, Pinecone, Supabase<br>
**[n8n workflow and code](https://github.com/Hassan-Shahzad2/Soc_Security)**

<br clear="all"><br>

<a href="https://github.com/Hassan-Shahzad2/Job_Helper"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/art-careerpulse-night.svg"><img src="assets/art-careerpulse.svg" width="370" align="left" alt="A pulse running along a line of dots"></picture></a>

### CareerPulse AI

Paste a resume and a job description. Get an ATS match score, a tailored CV with the changes highlighted, or a set of interview questions.

n8n, OpenAI, Supabase, Next.js<br>
**[Code](https://github.com/Hassan-Shahzad2/Job_Helper)**

<br clear="all"><br>

<a href="https://github.com/Hassan-Shahzad2/Feedback_responser"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/art-feedback-night.svg"><img src="assets/art-feedback.svg" width="370" align="left" alt="Scattered dots assembling into an envelope"></picture></a>

### Feedback Autoreply

Every piece of feedback gets a real answer. The workflow stores the message, asks an LLM for a personal reply and emails it back.

n8n, Groq, Supabase, Gmail API<br>
**[Code](https://github.com/Hassan-Shahzad2/Feedback_responser)**

<br clear="all"><br>

## Live projects

My focus is the AI and the workflows behind these. I build the interfaces with the help of AI tools.

<p><a href="https://hassanshahzad.site/">
<picture>
<source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/sites-narrow-night.svg">
<source media="(max-width: 640px)" srcset="assets/sites-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/sites-night.svg">
<img src="assets/sites.svg" width="100%" alt="Screenshots of my portfolio, Probe, ResumeScreen.AI and VYPER gliding past.">
</picture>
</a></p>

**[My portfolio](https://hassanshahzad.site/)** · **[Probe](https://probe-app-pi.vercel.app)** · **[ResumeScreen.AI](https://resume-validator-0wgp.onrender.com/)** · **[Sky & Salah](https://weather-forecast-pro.onrender.com/)** · **[VYPER](https://snakenostalgia.onrender.com)**

## Certificates

<p><a href="https://hassanshahzad.site/certifications">
<picture>
<source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/certs-narrow-night.svg">
<source media="(max-width: 640px)" srcset="assets/certs-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/certs-night.svg">
<img src="assets/certs.svg" width="100%" alt="20+ certificates, including Google AI Professional, AI Fluency for Builders from Anthropic and CodePath, Generative AI Developer from HEC Pakistan, Agentic AI Developer from Pak Angels, Ethics of AI from UNESCO and Intro to Data Science from Cisco.">
</picture>
</a></p>

From Google, Anthropic × CodePath, UNESCO, Cisco, HEC Pakistan, Pak Angels and more. **[See and verify all of them](https://hassanshahzad.site/certifications)**

- **AI Engineering & Automation Internship**, The Techzeen, where I built Probe
- **10Pearls SHINE Internship**, Cohort 10
- **BS Computer Science**, Iqra University, CGPA 3.75

## Tools I connect

<p>
<picture>
<source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/orbit-narrow-night.svg">
<source media="(max-width: 640px)" srcset="assets/orbit-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/orbit-night.svg">
<img src="assets/orbit.svg" width="100%" alt="n8n at the centre, surrounded by OpenAI, Pinecone, Supabase, Gmail, Python, Groq, React, Next.js, TypeScript, Flask, PostgreSQL and Whisper.">
</picture>
</p>

<details>
<summary><b>More projects</b></summary>
<br>

| Project | What it does | Built with |
| :-- | :-- | :-- |
| [Voice Ledger](https://github.com/Hassan-Shahzad2/Voice_Ledger) | Say an expense out loud and it's transcribed, parsed and filed | n8n, JavaScript |
| [Customer Escalation Portal](https://github.com/Hassan-Shahzad2/Customer_Feedback) | Takes feedback in any language and alerts the support team | n8n, JavaScript |
| [ChainCert](https://github.com/Hassan-Shahzad2/Degree_Checker) | Degrees anyone can verify, on a simulated blockchain | React, TypeScript |
| [CryptoShield](https://github.com/Hassan-Shahzad2/crypto-detector-new) | Checks Ethereum and Bitcoin wallets for signs of fraud | Python, Flask, Groq |
| [Nova](https://github.com/Hassan-Shahzad2/AI_Agent) | Streaming AI chat that keeps its API key on the server | NestJS, Gemini |
| [Sky & Salah](https://github.com/Hassan-Shahzad2/Weather_Forecast_Pro) | Weather and prayer times under a sky that matches the real one | React, TypeScript |
| [Tic Tac Toe AI](https://github.com/Hassan-Shahzad2/tic-tac-toe) | Hard mode is minimax with alpha-beta pruning | React, TypeScript |
| [VYPER](https://github.com/Hassan-Shahzad2/SnakeNostalgia) | Nokia-style Snake, keypad included | HTML, JavaScript |
| [AgentWeather](https://github.com/Hassan-Shahzad2/agentweather) | Lahore weather and air-quality forecasts, an internship project | Python, LangGraph |

</details>

<br>

<p><a href="mailto:contact.hassanshahzad@gmail.com?subject=Project%20enquiry">
<picture>
<source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/footer-narrow-night.svg">
<source media="(max-width: 640px)" srcset="assets/footer-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/footer-night.svg">
<img src="assets/footer.svg" width="100%" alt="Got an idea? Let's build it. Email me.">
</picture>
</a></p>
