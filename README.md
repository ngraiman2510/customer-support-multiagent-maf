<div align="center">

# ✨ Customer Support Agent

### A multi-team support desk built with Streamlit and Microsoft Agent Framework

Route a customer request to the right specialist, review the response, and keep a local transcript. The welcome suggestions disappear as soon as a prompt is submitted, keeping the in-progress chat focused.

[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Microsoft Agent Framework](https://img.shields.io/badge/Agents-Microsoft%20Agent%20Framework-5E5CE6)](https://learn.microsoft.com/agent-framework/)
[![Storage](https://img.shields.io/badge/Storage-SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)

</div>

<details>
<summary><strong>🧭 Jump to a section</strong></summary>

- [At a glance](#-at-a-glance)
- [How a request flows](#-how-a-request-flows)
- [Support teams](#-support-teams)
- [Get started](#-get-started)
- [Safety and evaluation](#-safety--evaluation)
- [Project map](#-project-map)
- [Main components](#-main-components)

</details>

---

## 📌 At a glance

| 💬 Chat UI | 🧭 Manager | 🧑‍💻 Specialists | 🛡️ Review | 🗄️ Local store |
|:---:|:---:|:---:|:---:|:---:|
| Streamlit | Routes and triages | Four departments | Checks draft replies | SQLite |

> **Current model:** `gpt-4o-mini` by default. Set `OPENAI_MODEL` to use another supported model.

## 🧭 How a request flows

```mermaid
flowchart TD
    C([Customer]) --> UI[Streamlit chat]
    UI --> P[Save customer message<br/>clear welcome suggestions]
    P --> G{Input checks}
    G -->|Allowed| M[Manager agent<br/>department · urgency · review flag]
    G -->|Blocked| H[Show safe response<br/>manual follow-up may be needed]
    M -->|IT| IT[IT specialist]
    M -->|HR| HR[HR specialist]
    M -->|Finance| FI[Finance specialist]
    M -->|Operations / general| OP[Operations or general specialist]
    IT --> R[Response evaluator]
    HR --> R
    FI --> R
    OP --> R
    R -->|Approved| A([Reply to customer])
    R -->|Rejected / invalid| H
    M -. route / review details .-> DB[(Local SQLite)]
    P -. customer message .-> DB
    A -. assistant reply .-> DB
    classDef customer fill:#e9f8f4,stroke:#42a68b,color:#174c40
    classDef interface fill:#eaf0ff,stroke:#4b73df,color:#20386e
    classDef agent fill:#f1edff,stroke:#7d61cc,color:#382a65
    classDef safety fill:#fff4df,stroke:#d69b35,color:#69480f
    classDef storage fill:#e8f5fb,stroke:#4387a6,color:#214757
    class C,A customer
    class UI,P interface
    class M,IT,HR,FI,OP,R agent
    class G,H safety
    class DB storage
```

<details>
<summary><strong>▶ Walk through one conversation</strong></summary>

```mermaid
sequenceDiagram
    actor Customer
    participant Chat as Streamlit chat
    participant Manager
    participant Team as Department agent
    participant Review as Reply evaluator
    participant DB as Local SQLite
    Customer->>Chat: Choose a suggestion or type a request
    Chat->>DB: Save the customer message
    Note over Chat: Clear welcome panel and show progress
    Chat->>Manager: Screened and redacted request
    Manager->>Team: Route with urgency and review context
    Team-->>Review: Draft response
    Review-->>Chat: Approve or fail closed
    Chat->>DB: Save assistant reply and status
    Chat-->>Customer: Display response
```

</details>

<details>
<summary>What happens at each step?</summary>

1. Submitting a typed or suggested prompt saves the customer message and clears the welcome panel before model work begins.
2. The chat UI redacts common email, phone, and government ID patterns, then screens for a small set of unsafe or prompt-extraction requests.
3. The manager returns a typed department, urgency, summary, and human-review decision.
4. The chosen specialist drafts a response using department-specific instructions.
5. A separate evaluator reviews the draft. Invalid or rejected review output fails closed and recommends human review.
6. Messages and response-review metadata are written to `data/support.db`.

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

<details>
<summary><strong>1. Create an environment and install dependencies</strong></summary>

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements
```

</details>

<details>
<summary><strong>2. Configure the model</strong></summary>

Copy `.env.example` to `.env` and set your key:

```dotenv
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-4o-mini
```

Keep `.env` private; it is excluded from Git.

</details>

<details>
<summary><strong>3. Launch the app</strong></summary>

```bash
streamlit run app.py
```

The app opens in your browser. To configure VS Code debugging, select the project virtual environment as the Python interpreter and launch Streamlit with `app.py` as the entry point. If a model request fails, the chat shows a reference ID and the Streamlit terminal logs a redacted error summary.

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
- A failed request is recorded in the local transcript; the app does not create a support ticket or notify a human agent automatically. “Manual follow-up” is a recommendation to the user, not an integrated handoff.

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
└── requirements                  # Pinned Python environment dependencies
```

## 🔎 Main components

- [`app.py`](app.py) — Streamlit interface and request lifecycle
- [`customer_chat_agent/agents.py`](customer_chat_agent/agents.py) — Microsoft Agent Framework agents and guardrails
- [`customer_chat_agent/store.py`](customer_chat_agent/store.py) — local SQLite storage
- [`style/styles.css`](style/styles.css) — theme and layout styles
- [`evaluations.py`](evaluations.py) — deterministic and model-based evaluation commands
- [`requirements`](requirements) — pinned Python dependencies for this workspace
