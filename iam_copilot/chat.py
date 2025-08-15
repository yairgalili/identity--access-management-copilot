\
import re
from typing import Dict, Any, List
from .engine import IAMEngine

HELP = """
Available commands (free-form works too):
  help                                  Show this help
  stats                                  Show counts for key insights
  list inactive [days=N]                 List inactive active users older than N days (default 90)
  list never-logged-in                   List users who never logged in
  list no-mfa                            List active users with MFA disabled
  list weak-mfa                          List active users with weak MFA (sms/email)
  list service-accounts                  List service accounts
  list local-accounts                    List active users with local accounts
  list recently-joined [days=N]          List active users who joined within N days (default 30)
  list partially-offboarded              List offboarded users who still retain access
  show user <email|name>                 Show details for a specific user
  quit/exit                              Leave the copilot
"""

class Copilot:
    def __init__(self, engine: IAMEngine):
        self.engine = engine

    def _fmt_users(self, users: List[Dict[str, Any]]) -> str:
        if not users:
            return "No users found."
        lines = []
        for u in users:
            lines.append(f"- {u['name']} <{u['email']}> | dept={u['department']} | pos={u['position']} | last_login={u.get('last_login')} | MFA={u.get('mfa_status')}({u.get('mfa_method')}) | status={u.get('employment_status')}")
        return "\n".join(lines)

    def handle(self, text: str) -> str:
        t = text.strip().lower()

        if t in ("help", "?"):
            return HELP.strip()

        if t in ("stats", "summary", "counts"):
            return "\n".join([f"{k}: {v}" for k, v in self.engine.summary_counts().items()])

        # list inactive [days=N]
        m = re.search(r"list\s+inactive(?:\s+days=(\d+))?", t)
        if m:
            days = int(m.group(1)) if m.group(1) else 90
            return self._fmt_users(self.engine.inactive_users(days))

        if "never-logged-in" in t or "never logged in" in t:
            return self._fmt_users(self.engine.never_logged_in_users())

        if "no-mfa" in t or "no mfa" in t:
            return self._fmt_users(self.engine.no_mfa_users())

        if "weak-mfa" in t or "weak mfa" in t:
            return self._fmt_users(self.engine.weak_mfa_users())

        if "service-accounts" in t or "service accounts" in t:
            return self._fmt_users(self.engine.service_accounts())

        if "local-accounts" in t or "local accounts" in t:
            return self._fmt_users(self.engine.local_accounts())

        m = re.search(r"list\s+recently-joined(?:\s+days=(\d+))?", t)
        if m:
            days = int(m.group(1)) if m.group(1) else 30
            return self._fmt_users(self.engine.recently_joined(days))

        if "partially-offboarded" in t or "partially offboarded" in t:
            return self._fmt_users(self.engine.partially_offboarded())

        m = re.search(r"show\s+user\s+(.+)$", text.strip(), flags=re.IGNORECASE)
        if m:
            q = m.group(1).strip().lower()
            for u in self.engine.users:
                if u["email"].lower() == q or u["name"].lower() == q:
                    d = self.engine.describe_user(u)
                    # Pretty-print
                    lines = [f"{k}: {v}" for k, v in d.items()]
                    return "\n".join(lines)
            return "User not found."

        # Fallback: try to infer intent with keywords
        if "inactive" in t:
            return self._fmt_users(self.engine.inactive_users())
        if "never" in t and "login" in t:
            return self._fmt_users(self.engine.never_logged_in_users())
        if "no mfa" in t or "mfa disabled" in t:
            return self._fmt_users(self.engine.no_mfa_users())
        if "weak mfa" in t or "sms" in t:
            return self._fmt_users(self.engine.weak_mfa_users())
        if "service" in t and "account" in t:
            return self._fmt_users(self.engine.service_accounts())
        if "local" in t and "account" in t:
            return self._fmt_users(self.engine.local_accounts())
        if "recent" in t or "joined" in t or "new hire" in t:
            return self._fmt_users(self.engine.recently_joined())
        if "offboard" in t:
            return self._fmt_users(self.engine.partially_offboarded())

        return "Sorry, I didn't understand. Type 'help' to see commands."
