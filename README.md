# ForwardGraph

**Deterministic Mutation-Aware Public Notice Auditor & Cross-Lingual Lineage Engine**

Built for **THE FROZEN IDEAS** (PES College of Engineering, Mandya & ISTE) — **Open Innovation** track (*Misinformation Verification Tool*).

---

## Why ForwardGraph?

Generic fake-news detectors pass pasted text to an LLM and ask *"Is this true or false?"*—which hallucinates sources, misses subtle numeric/date mutations, and fails offline.

Genuine public notices (scholarships, recruitment notifications, university exam circulars, welfare schemes) mutate on WhatsApp via small, high-impact edits:
- Inflating payout amounts (e.g., `₹5,000` -> `₹15,000`)
- Shifting deadlines earlier to trigger panic (`20 Dec 2026` -> `08 Dec 2026`)
- Swapping `.gov.in` / `.nic.in` / `.ac.in` links for phishing domains (`ssp-karnataka-verify.in`)

**ForwardGraph** solves this deterministically:
1. **Cross-Lingual Semantic Matching (EN & ಕನ್ನಡ):** Matches incoming forwards against a trusted official registry using `l3cube-pune/indic-sentence-similarity-sbert` (configurable to `krutrim-ai-labs/Vyakyarth`).
2. **Offline-Safe Hybrid Extraction:** Uses optional LLM JSON normalization (`GEMINI_API_KEY` or `OPENAI_API_KEY`) paired with a deterministic English + Kannada regex/numeral/month parser fallback. **Truth verdicts are never decided by an LLM.**
3. **Three-State Calibrated Verdicts:**
   - `MATCHES SOURCE` (Green)
   - `CONTRADICTS SOURCE` (Red)
   - `UNVERIFIED` (Amber — never labels unverified rumors as "False")
4. **Interactive Mutation Lineage Graph:** Visualizes semantic similarity & claim-edit distance across submitted variants in React Flow (`@xyflow/react`).
5. **Bilingual WhatsApp Correction Cards:** Generates copy-ready English and Kannada debunk replies citing exact official values and verified URLs.

---

## Project Structure

```text
Frozen/
├── README.md
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py              # FastAPI REST endpoints
│   │   ├── config.py            # Model config, threshold (0.42), optional LLM keys
│   │   ├── database.py          # SQLite schema & CRUD helpers
│   │   ├── embeddings.py        # SentenceTransformer loader & cosine similarity
│   │   ├── extractor.py         # Hybrid LLM JSON + deterministic EN/KN extractor
│   │   ├── auditor.py           # Deterministic field comparator & token diff
│   │   ├── reply_generator.py   # Bilingual EN/KN WhatsApp correction cards
│   │   └── seed_data.py         # 4 official notices + 14 EN/KN variants
│   └── tests/
│       └── test_auditor.py      # Automated EN/KN mutation & verdict tests
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── src/
        ├── App.jsx
        ├── api/client.js
        └── components/
            ├── IntakePanel.jsx
            ├── AuditTable.jsx
            ├── TextDiffViewer.jsx
            ├── MutationGraph.jsx
            └── ReplyCard.jsx
```

---

## Quick Start

### Windows (PowerShell)

**1. Start the Backend (Terminal 1):**
```powershell
python -m venv backend\.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --reload --port 8000
```

*(One-liner to run backend + frontend together in PowerShell once dependencies are installed):*
```powershell
Start-Process -NoNewWindow backend\.venv\Scripts\uvicorn.exe -ArgumentList "app.main:app --app-dir backend --port 8000"; npm.cmd --prefix frontend run dev
```

**2. Start the Frontend (Terminal 2):**
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open **http://localhost:5173** in your browser.

---

### Linux / macOS (Bash)

**1. Install & Start Backend + Frontend:**
```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
npm --prefix frontend install

# Run both servers with one command
backend/.venv/bin/uvicorn app.main:app --app-dir backend --port 8000 & npm --prefix frontend run dev
```

---

## Running Automated Tests

```powershell
# Windows
backend\.venv\Scripts\pytest.exe backend\tests\test_auditor.py -v
```

```bash
# Linux / macOS
backend/.venv/bin/pytest backend/tests/test_auditor.py -v
```

---

## API Endpoints

- `GET /api/health` — Health & model configuration check
- `GET /api/notices` — List all official notices with tracked variant counts
- `POST /api/analyze` — Audit a forwarded English or Kannada message (`{"text": "..."}`)
- `GET /api/graph/{notice_id}` — React Flow formatted `{ notice, nodes, edges }` lineage graph
- `GET /api/variants/{variant_id}` — Detailed audit report and bilingual reply cards for a variant
- `POST /api/reset` — Reset SQLite database (`backend/forwardgraph.db`) to the clean 4-notice / 14-variant baseline
