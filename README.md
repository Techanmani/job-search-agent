# Job-search agent (Claude Code)

An agent that runs my IT job search end to end: it searches LinkedIn for fresh offers, scores them against my real CV, writes a tailored CV for each one and applies on the company's own site, while a human approves every application.

Built by the team behind **[Taskboost.ai](https://www.taskboost.ai/)**.

## About Taskboost.ai

Taskboost.ai builds AI agents and automations for e-commerce and real-estate businesses, from the first idea to go-live:

- **LLM agents with tool/function calling**, for example a WhatsApp agent that answers real-estate leads on its own and hands only the qualified ones to a human agent.
- **RAG systems** that power automated customer interaction.
- **Automations and cloud integrations** with Python, n8n and AWS, using REST APIs and event-driven workflows.
- Agents are evaluated against test datasets and metrics, and failures raise an alert instead of failing silently.

This repository is one of those agents, applied to a problem I had myself: a job search.

## How it works

The "agent" is Claude Code working inside this folder:

- `CLAUDE.md`: role and rules (the master prompt).
- `.claude/commands/`: the daily routine as slash commands.
- `scripts/`: the deterministic parts, so the model never hand-edits critical data.

| Script | What it does |
|---|---|
| `tracker.py` | Single source of truth for applications (CSV + formatted Excel). Blocks duplicates. |
| `carpeta_cv.py` | Finds or creates the CV folder and one folder per offer. |
| `generar_cv.py` / `md2pdf.py` | Markdown CV → Word + PDF. |
| `keywords_ats.py` | Checks that every ATS keyword in the CV is backed by the master CV, and that none of the missing ones slipped in. |
| `pendientes.py` | Queue of things only the human can do (logins, captchas, open questions). The agent parks them and keeps working. |
| `alerta.py` | Sound + optional phone push (ntfy) when the agent needs the human. |
| `linkedin_busqueda.py` | Builds the LinkedIn search URLs from the preferences file. |

### Guardrails (the important part)

- **Never invents experience.** Any keyword not backed by `perfil/cv_maestro.md` is logged as a gap, not written into the CV.
- **Human in the loop.** Nothing is sent without explicit approval. Unknown form questions stop the agent and go to the pending queue.
- **Never reports "sent" without seeing the confirmation on screen.**
- **No anti-bot tricks.** Captchas, logins and account creation are handed to the human. One application at a time, at human pace.
- **No duplicates.** Same company + same role = one application; max 2 per company in 30 days.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp perfil/cv_maestro.example.md  perfil/cv_maestro.md
cp perfil/respuestas.example.md  perfil/respuestas.md
cp perfil/preferencias.example.yaml perfil/preferencias.yaml
.venv/bin/python scripts/carpeta_cv.py
```

Fill in the three `perfil/` files (they are git-ignored, so personal data never gets committed), connect Claude in Chrome with your LinkedIn session, and run `/lote-diario` in Claude Code.

PDF generation uses Microsoft Word or LibreOffice.

## Daily use

| When | Command |
|---|---|
| First time | `/analizar-perfil` |
| Every morning | `/lote-diario` → shows the top 20 and waits for you to choose |
| Any time | `/top` |
| After review | `apruebo 1, 3, 5` and then `/aplicar` |
| Applied manually | `/registrar <url>` |
| End of day | `/informe` |

## Honest limits

LinkedIn's terms forbid bots. The agent uses your own browser, goes slowly, one offer at a time, and stops on any captcha or warning, but some risk to the account remains.

## License

MIT: free to use, modify and share. Bring your own CV and preferences: the `perfil/` files in this repo are empty templates.
