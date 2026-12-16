
# The Gemini Chronicle Agent (TGCA)

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automated-2088FF.svg)
![Gemini API](https://img.shields.io/badge/Google_Gemini-Powered-FFD42B.svg)
![Data](https://img.shields.io/badge/Data-Markdown-lightgrey.svg)

> A fully autonomous, serverless intelligence pipeline that researches, writes, and permanently archives a daily global news briefing using Google's Gemini API and GitHub Actions.

Runs daily via GitHub Actions **->** Queries Gemini **->** Generates Markdown **->** Commits to Repo **->** Sends HTML Email.

---

## The Origin Story

Every useful system starts with friction. This one started with my mornings.

*   **Phase 1: The Infinite Scroll:** I am deeply interested in global events, but staying informed meant jumping across dozens of sources every morning. It was fragmented, inefficient, and forgettable. By the next day, most of what I read was gone.
*   **Phase 2: The Manual Prompt:** To fix this, I built a structured deep-search prompt and ran it through Gemini daily. The output was concise and high-signal. But this created a new problem: digital clutter. Chat logs piled up, organization broke down, and busy days meant skipping the process entirely.
*   **Phase 3: The Broken Archive:** I tried manually saving outputs into dated files. That failed quickly. Manual effort did not scale, file organization became messy, and commits were inconsistent. The solution became another chore.
*   **Phase 4: The Breakthrough:** The turning point was a simple question: *What if this system ran entirely on its own and archived itself?* 

That led to discovering GitHub Actions as a serverless execution layer. From there, I built a fully automated pipeline that runs daily without intervention, queries Gemini for real-time intelligence, generates a clean Markdown report, commits it directly to this repository, and sends a formatted HTML briefing via email. 

Now, the system runs automatically, and the archive grows every day.

---

## System Architecture

TGCA uses GitHub as a complete execution and storage environment.
```mermaid
graph TD
    %% Define Logical Subgraphs for visual grouping
    subgraph Orchestration ["Execution Layer"]
        A([GitHub Actions Cron Job])
    end

    subgraph Core ["Intelligence Engine"]
        B[[Python Master Script]]
        C{Google Gemini API}
    end

    subgraph Pipeline ["Storage & Distribution"]
        D[(Flat-File Repo Archive)]
        E[/HTML Email Engine/]
    end

    subgraph Impact ["Long-Term Value"]
        F[Permanent Global Dataset]
        G([GNPS Subscribers])
    end

    %% Process Flow with distinct arrow types
    A ==>|03:42 and 20:42 IST| B
    
    B -- "1. Dual-Key Fallback Query" --> C
    C -- "2. Returns Curated Intelligence" --> B
    
    B ==>|"3. Generates YYYY-MM-DD.md"| D
    B ==>|"4. Formats summary locally"| E
    
    D -.->|"Compounds over time into"| F
    E ===>|"Delivers Daily Briefing"| G

    %% Styling (Allows GitHub to naturally adapt to Light/Dark mode)
    style Orchestration fill:transparent,stroke:#3b82f6,stroke-width:2px,stroke-dasharray: 5 5
    style Core fill:transparent,stroke:#10b981,stroke-width:2px,stroke-dasharray: 5 5
    style Pipeline fill:transparent,stroke:#f59e0b,stroke-width:2px,stroke-dasharray: 5 5
    style Impact fill:transparent,stroke:#8b5cf6,stroke-width:2px,stroke-dasharray: 5 5
```

### 1. The Pulse (GitHub Actions)
A scheduled YAML workflow acts as a cron job, spinning up a fresh Linux environment daily.

### 2. The Brain (Gemini API)
A custom Python script that:
*   Authenticates securely using environment secrets.
*   Uses a dual-key failover (`GEMINI_API_KEY`, `GEMINI_API_KEY_2`) for enterprise reliability.
*   Performs live web-informed queries.
*   Generates a structured global intelligence report.

### 3. The Ledger (Flat-File Archive)
*   Automatically creates year-based directories (e.g., `/2026/`).
*   Stores each report identically as `YYYY-MM-DD.md`.
*   Maintains a clean chronological dataset with zero database overhead.

### 4. The Designer (HTML Generation)
Python escapes the summary and links to the archive. No extra model call is needed.

---

## Example Output
```text
TGCA/
├── 2026/
│   ├── 2026-03-27.md
│   ├── 2026-03-28.md
│   └── 2026-03-29.md
└── generate_news.py
```
*Each file contains a structured daily intelligence brief covering global events, tech trends, and economic shifts.*

---

## Long-Term Vision

This system is designed to accumulate value over time.

*   **In 1 Year:** Approximately 365 structured reports forming a complete reference of global events.
*   **In 3-5 Years:** A clean, massive dataset that can be used for trend analysis, pattern tracking, and historical queries.
*   **In 10-20 Years:** A compact archive representing a long-term record of global developments and AI-generated summaries.

All data is stored purely in Markdown, ensuring ultimate portability and long-term accessibility across any future technology.

---

## Setup and Deployment

The generator uses Python 3.12 and the standard library. Run `python -m unittest -v` for offline tests. Run `python generate_news.py` in a clean checkout to generate local files without pushing or sending email.

In **Settings → Secrets and variables → Actions**, configure these repository secrets.

- `GEMINI_API_KEY` enables Gemini analysis. `GEMINI_API_KEY_2` is an optional spare.
- `GMAIL_USER` and `GMAIL_APP_PASSWORD` enable delivery to the configured Gmail address after a successful push. Without them the archive still updates.

The generator checks recent Google News RSS items and tries Gemini Flash with Google Search. If grounding fails, it can retry with just the headlines. Check the source label at the top of the report. When no complete analysis is available, a dated headline digest with links can be published instead. A digest never replaces a full edition for the same IST date. Without recent headlines or a grounded report the run fails before writing files.

The workflow in `.github/workflows/daily_news.yml` runs on main at 03:42 and 20:42 IST. Use **Actions → The Gemini Chronicle Agent → Run workflow** to publish manually. Code pushes run tests and a live generation preview without publishing or emailing.
