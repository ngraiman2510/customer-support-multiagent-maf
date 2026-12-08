<div align="center">

# ✨ Customer Support Agent

### A multi-team support desk built with Streamlit and Microsoft Agent Framework

Route a customer request to the right specialist, review the response, and keep a local transcript.

[Get started](#-get-started) · [Explore the flow](#-how-a-request-flows) · [Teams](#-support-teams) · [Safety and evaluation](#-safety--evaluation) · [Project map](#-project-map)

</div>

---

## At a glance

| 💬 Chat UI | 🧭 Manager | 🧑‍💻 Specialists | 🛡️ Review | 🗄️ Local store |
|:---:|:---:|:---:|:---:|:---:|
| Streamlit | Routes and triages | Four departments | Checks draft replies | SQLite |

> **Current model:** `gpt-4o-mini` by default. Set `OPENAI_MODEL` to use another supported model.

## 🧭 How a request flows

```mermaid
flowchart LR
    C[Customer] --> UI[Streamlit chat]
    UI --> G[Input guardrails<br/>redact and screen]
    G --> M[Manager agent<br/>route · urgency · escalation]
    M -->|IT| IT[IT specialist]
    M -->|HR| HR[HR specialist]
    M -->|Finance| FI[Finance specialist]
    M -->|Operations / general| OP[Operations or general specialist]
    IT --> R[Response evaluator]
    HR --> R
    FI --> R
    OP --> R
    R -->|Approved| A[Reply to customer]
    R -->|Rejected / invalid| H[Escalate for human review]
    M -. transcript & review metadata .-> DB[(Local SQLite)]
    UI -. transcript .-> DB
```

<details>
<summary>What happens at each step?</summary>

1. The chat UI redacts common email, phone, and government ID patterns, then screens for a small set of unsafe or prompt-extraction requests.
2. The manager returns a typed department, urgency, summary, and human-review decision.
3. The chosen specialist drafts a response using department-specific instructions.
4. A separate evaluator reviews the draft. Invalid or rejected review output fails closed and recommends human review.
5. Messages and response-review metadata are written to `data/support.db`.

</details>

## 🏢 Support teams

| Team | Helps with |
|---|---|
| ⌘ **IT** | Devices, account access, software, networks, and security concerns |
| ♧ **Human Resources** | Benefits, leave, payroll questions about employment, and workplace matters |
| $ **Finance & Billing** | Invoices, charges, refunds, and payment questions |
| ↗ **Operations** | Orders, delivery, and service fulfilment |
| ✳ **General Support** | Requests that do not fit a specialist team |

## 🚀 Get started

<details open>
<summary><strong>1. Create an environment and install dependencies</strong></summary>

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

</details>

<details open>
<summary><strong>2. Configure the model</strong></summary>

Copy `.env.example` to `.env` and set your key:

```dotenv
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-4o-mini
```

Keep `.env` private; it is excluded from Git.

</details>

<details open>
<summary><strong>3. Launch the app</strong></summary>

```bash
streamlit run app.py
```

The app opens in your browser. To configure VS Code debugging, select the project virtual environment as the Python interpreter and launch Streamlit with `app.py` as the entry point.

</details>

## 🛡️ Safety & evaluation

| Check | What it does |
|---|---|
| Input handling | Redacts common identifiers and screens for selected unsafe prompt patterns |
| Department guidance | Tells specialists not to request credentials or invent system actions and outcomes |
| Structured decisions | Uses typed routing and review responses |
| Fail-closed review | Escalates when the reviewer rejects a draft or returns invalid output |
| Offline evaluation | Checks the deterministic input guardrail cases without a model call |
| Live routing evaluation | Optionally calls the configured model against labeled routing cases |

Run the offline checks:

```bash
python evaluations.py
```

Run offline checks plus model-based routing checks (uses the configured model and may incur API charges):

```bash
python evaluations.py --live
```

<details>
<summary><strong>Important limitations</strong></summary>

- The input screen uses simple patterns and is not a complete safety or privacy filter.
- Review agents can make mistakes. Validate routing and response quality against your own policies and test cases before production use.
- SQLite is intended as a local starter store, not a concurrent or production database.
- The transcript is stored locally, but the starter UI does not yet provide a conversation-history browser.

</details>

## 🗂️ Project map

```text
customer-chat-agent-maf/
├── app.py                       # Streamlit entry point and interface
├── style/
│   └── styles.css               # Application styling loaded by app.py
├── customer_chat_agent/
│   ├── __init__.py              # Python package marker
│   ├── agents.py                # Manager, department agents, response evaluator
│   └── store.py                 # SQLite transcript persistence
├── data/                        # Local database, created at runtime
├── evaluations.py               # Offline checks and optional live routing evaluation
├── .env.example                 # Environment variable template
└── requirements.txt             # Python dependencies
```

## 🔎 Main components

- [`app.py`](app.py) — Streamlit interface and request lifecycle
- [`customer_chat_agent/agents.py`](customer_chat_agent/agents.py) — Microsoft Agent Framework agents and guardrails
- [`customer_chat_agent/store.py`](customer_chat_agent/store.py) — local SQLite storage
- [`style/styles.css`](style/styles.css) — theme and layout styles
- [`evaluations.py`](evaluations.py) — deterministic and model-based evaluation commands
