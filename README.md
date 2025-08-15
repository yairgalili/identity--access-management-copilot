# IAM Copilot (Mock) — CLI & Rule-Based Insights

This project delivers a lightweight IAM Copilot that runs locally with **mock data**, a **Python module** for insights, and a **simple CLI** for chat-style interaction.

## Features
- **Mock data** for Users, Roles, Applications, Groups, Resources, and Access Policies
- Insight queries:
  - Partially offboarded users
  - Inactive users (configurable days)
  - Never logged in
  - No MFA
  - Weak MFA (sms/email)
  - Service accounts
  - Local accounts
  - Recently joined users (configurable days)
- **Explain a user**: fetch roles, apps, groups, MFA and login info
- **Chat/CLI** with simple natural-language intent matching

## Project Layout
```
iam_copilot_project/
├─ data/
│  └─ mock_iam_data.json
├─ iam_copilot/
│  ├─ __init__.py
│  ├─ engine.py
│  ├─ chat.py
│  └─ cli.py
└─ README.md
```

## Quickstart

1. **Download the project zip** from the Chat response.
2. (Optional) Create a virtual env and activate it (Python 3.9+ recommended).
3. Run the CLI:
   ```bash
   python -m iam_copilot.cli --data data/mock_iam_data.json
   ```

You should see:
```
👋 IAM Copilot ready. Type 'help' for commands. Type 'quit' to exit.
>
```

## CLI Commands
Type `help` to see:
```
help
stats
list inactive [days=N]
list never-logged-in
list no-mfa
list weak-mfa
list service-accounts
list local-accounts
list recently-joined [days=N]
list partially-offboarded
show user <email|name>
quit/exit
```

Examples:
```
stats
list inactive days=120
list never logged in
list weak mfa
show user dana.cohen@example.com
```

## Implementation Notes
- The engine fixes "today" at **2025-08-15** to keep results consistent.
- **Weak MFA** is treated as `sms` or `email`. Strong methods include `totp`, `webauthn`, `u2f`, `push`.
- **Local accounts** are users with `account_type = "local"`. Some applications also have `auth_mode = "local"`.
- **Partially offboarded**: `employment_status = "offboarded"` **AND** still has any roles/apps/groups.
- The "chat" is rule-based; you can swap in any LLM later by replacing `Copilot.handle(...)` with an API call and mapping intents to engine functions.

## Extending
- Replace the fixed `today` date in `engine.py` with `date.today()` for real-time behavior.
- Add CSV/SQLite loaders or write-backs.
- Add policies and automated remediation suggestions (e.g., remove roles from offboarded users).

## License
MIT (for this mock project in your org/lab).
