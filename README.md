# 🛡️ IAM Copilot: Identity & Access Management Assistant

An AI-powered **IAM (Identity and Access Management) Copilot** built using a free LLM to analyze identity data, detect security risks, and provide actionable insights — all through a simple command-line interface.

---

## ✅ Features

- **Mock IAM Data Generation** for Users, Roles, Applications, Groups, Resources, and Policies.
- **Insight Detection** on:
  - Partially offboarded users
  - Inactive users
  - Never logged-in users
  - MFA (Multi-Factor Authentication) status (missing or weak)
  - Service accounts
  - Local accounts
  - Recently joined users
- **Natural Language Query Interface**
- **Simple CLI** to chat with the IAM Copilot.
- **Extensible Python module** for integration and future enhancements.

---

## 📁 Data Model

The IAM Copilot uses the following entities:

### 1. **Users**
| Field | Type |
|------|------|
| user_id | str |
| name | str |
| email | str |
| department | str |
| position | str |
| employment_start_date | str (YYYY-MM-DD) |
| last_login | str (YYYY-MM-DD) or null |
| mfa_status | bool |
| mfa_method | str (e.g., "SMS", "TOTP", "FIDO2", "Email") |
| is_service_account | bool |
| is_local_account | bool |
| is_active | bool |

### 2. **Roles**
| Field | Type |
|------|------|
| role_id | str |
| role_name | str |
| description | str |
| permissions | list[str] |
| associated_users | list[str] (user_ids) |

### 3. **Applications**
| Field | Type |
|------|------|
| app_id | str |
| app_name | str |
| description | str |
| associated_users | list[str] |

### 4. **Groups**
| Field | Type |
|------|------|
| group_id | str |
| group_name | str |
| description | str |
| associated_users | list[str] |

### 5. **Resources**
| Field | Type |
|------|------|
| resource_id | str |
| resource_name | str |
| description | str |
| associated_roles | list[str] |

### 6. **Access Policies**
> *(Not modeled in detail; implied via role-resource and user-role mappings.)*

---

## 🧪 Mock Data Generation

- Generated **20+ realistic users** (mix of employees, service accounts, departments).
- **5 roles** (e.g., Admin, Developer, Viewer, Auditor, ServiceOperator).
- **5 applications** (e.g., HR System, CI/CD, Dashboard, CRM, Internal API).
- **3 groups** (e.g., Engineering, Finance, Admins).
- **5 resources** (e.g., Database, S3 Bucket, API Gateway, Audit Log, Config Store).

Data is saved in:
- `data/mock_iam_data.json` (JSON format)
- Optionally: `data/iam.db` (SQLite database)

---

## 🤖 IAM Copilot Functionality

The copilot can answer questions like:

> "Who are the users without MFA enabled?"

> "List all service accounts in the Engineering department."

> "Show me users who haven’t logged in for over 90 days."

> "Which users were recently onboarded in the last 30 days?"

> "Are there any users still assigned to apps after offboarding?"

The system uses:
- **Rule-based insight detection** (via Python functions).
- **LLM-powered natural language understanding** (via local LLM like `phi3`, `TinyLlama`, or `Mistral` via Ollama).

---

## 🧩 Implementation

### Tech Stack
- **Python 3.10+**
- **Ollama** (for local LLM inference) – supports `llama3`, `phi3`, `mistral`, etc.
- **Typer** or **argparse** for CLI
- **Jinja2** for prompt templating
- **JSON/SQLite** for data storage

### Directory Structure

```
iam-copilot/
├── data/
│   ├── mock_iam_data.json
│   └── iam.db (optional)
├── src/
│   ├── data_generator.py
│   ├── iam_analyzer.py
│   ├── llm_interface.py
│   └── cli.py
├── README.md
└── requirements.txt
```

---

## 🚀 How to Run

### 1. Prerequisites

Install:
- [Python 3.10+](https://www.python.org/)
- [Ollama](https://ollama.com) (or use Hugging Face `transformers` + local model)

```bash
# Install Ollama and pull a model
ollama pull phi3
# or: ollama pull llama3
```

### 2. Setup

```bash
git clone https://github.com/yourusername/iam-copilot.git
cd iam-copilot
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Generate Mock Data

```bash
python src/data_generator.py
```

> Generates `data/mock_iam_data.json` and optionally populates `iam.db`.

### 4. Run the IAM Copilot CLI

```bash
python src/cli.py
```

### 5. Chat Example

```text
> Hello, who are the users without MFA?

🔍 Analyzing...
✅ Found 6 users without MFA:
  - Alice Johnson (alice@company.com) – HR Dept
  - Bob Smith (bob@company.com) – Engineering
  - svc-cicd-bot (bot@company.com) – CI/CD Service
  ...

💡 Recommendation: Enforce MFA for all users, especially service accounts.

> Show inactive users (no login in 90+ days)

🔍 Scanning...
✅ 4 inactive users found:
  - David Kim – Last login: 2024-01-10
  ...
```

---

## 🔍 Insights Detection Logic

The `iam_analyzer.py` module includes functions for:

| Insight | Detection Logic |
|--------|-----------------|
| **Partially Offboarded** | User has `is_active=False` but still appears in any app/group/role |
| **Inactive Users** | `last_login` older than 90 days and `is_active=True` |
| **Never Logged In** | `last_login` is `null` and `employment_start_date` < 7 days ago |
| **No MFA** | `mfa_status == False` |
| **Weak MFA** | `mfa_method` in ["SMS", "Email"] |
| **Service Accounts** | `is_service_account == True` |
| **Local Accounts** | `is_local_account == True` |
| **Recently Joined** | `employment_start_date` within last 30 days |

---

## 💬 LLM Integration

Uses **Ollama** to run a local LLM for natural language understanding.

```python
# llm_interface.py
def query_llm(prompt: str) -> str:
    response = subprocess.run(
        ["ollama", "run", "phi3"],
        input=prompt,
        capture_output=True,
        text=True,
        encoding='utf-8'
    )
    return response.stdout
```

Prompt includes:
- System context: "You are an IAM security assistant..."
- JSON-formatted insight results
- User question

---

## 📄 Documentation

### User Guide

1. **Start the CLI**: `python src/cli.py`
2. **Ask questions** in natural language about users, roles, MFA, etc.
3. **Review insights** generated from rules and explained by the LLM.
4. **Exit** with `exit` or `quit`.

### Developer Guide

- Extend `iam_analyzer.py` to add new insight rules.
- Modify prompts in `llm_interface.py` for better LLM responses.
- Connect to real IAM systems (e.g., Okta, Azure AD) by replacing `data_generator.py`.

---

## 📎 Deliverables

✅ **Completed:**

| Deliverable | Location |
|-----------|----------|
| Mock Data (JSON) | `data/mock_iam_data.json` |
| SQLite DB (optional) | `data/iam.db` |
| Python Module | `src/iam_analyzer.py`, `data_generator.py` |
| CLI Interface | `src/cli.py` |
| Documentation | `README.md` |

---

## 🛠️ Future Enhancements

- Connect to real IAM APIs (Okta, Azure AD, etc.)
- Web UI using Streamlit or FastAPI + React
- Automated report generation (PDF/CSV)
- Anomaly detection with ML
- Role mining and least privilege suggestions

