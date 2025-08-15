\
import json
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional

DATE_FMT = "%Y-%m-%d"

def _parse_date(d: Optional[str]) -> Optional[date]:
    if not d:
        return None
    try:
        return datetime.strptime(d, DATE_FMT).date()
    except Exception:
        try:
            # Some ISO strings might include time
            return datetime.fromisoformat(d).date()
        except Exception:
            return None

class IAMEngine:
    """
    Loads mock data and provides insight queries.
    """
    def __init__(self, data: Dict[str, Any]):
        self.data = data
        self.users = data.get("users", [])
        self.roles = data.get("roles", [])
        self.apps = data.get("applications", [])
        self.groups = data.get("groups", [])
        self.resources = data.get("resources", [])
        self.policies = data.get("access_policies", [])
        self.today = date(2025, 8, 15)  # fixed for reproducibility

        # Build quick lookups
        self.app_by_id = {a["application_id"]: a for a in self.apps}
        self.role_by_id = {r["role_id"]: r for r in self.roles}
        self.group_by_id = {g["group_id"]: g for g in self.groups}

    @classmethod
    def from_path(cls, path: str) -> "IAMEngine":
        with open(path, "r") as f:
            data = json.load(f)
        return cls(data)

    # ---- Helper filters ----
    def inactive_users(self, days: int = 90) -> List[Dict[str, Any]]:
        cutoff = self.today - timedelta(days=days)
        res = []
        for u in self.users:
            last = _parse_date(u.get("last_login"))
            if last and last < cutoff and u.get("employment_status") == "active":
                res.append(u)
        return res

    def never_logged_in_users(self) -> List[Dict[str, Any]]:
        return [u for u in self.users if u.get("last_login") in (None, "None") and u.get("employment_status") == "active"]

    def no_mfa_users(self) -> List[Dict[str, Any]]:
        return [u for u in self.users if u.get("mfa_status") == "disabled" and u.get("employment_status") == "active"]

    def weak_mfa_users(self) -> List[Dict[str, Any]]:
        weak = {"sms", "email"}
        return [u for u in self.users if u.get("mfa_status") == "enabled" and (u.get("mfa_method") in weak) and u.get("employment_status") == "active"]

    def service_accounts(self) -> List[Dict[str, Any]]:
        return [u for u in self.users if u.get("is_service_account")]

    def local_accounts(self) -> List[Dict[str, Any]]:
        return [u for u in self.users if u.get("account_type") == "local" and u.get("employment_status") == "active"]

    def recently_joined(self, days: int = 30) -> List[Dict[str, Any]]:
        cutoff = self.today - timedelta(days=days)
        res = []
        for u in self.users:
            start = _parse_date(u.get("employment_start_date"))
            if start and start >= cutoff and u.get("employment_status") == "active":
                res.append(u)
        return res

    def partially_offboarded(self) -> List[Dict[str, Any]]:
        # Offboarded users who still have any group/app/role
        res = []
        for u in self.users:
            if u.get("employment_status") == "offboarded":
                still_has = any([u.get("associated_roles"), u.get("associated_apps"), u.get("associated_groups")])
                if still_has:
                    res.append(u)
        return res

    # ---- Explain helpers ----
    def describe_user(self, u: Dict[str, Any]) -> Dict[str, Any]:
        def names(ids, lookup):
            return [lookup[i]["name"] if "name" in lookup.get(i, {}) else lookup[i].get("role_name", i) for i in ids if i in lookup]
        return {
            "user_id": u["user_id"],
            "name": u["name"],
            "email": u["email"],
            "department": u["department"],
            "position": u["position"],
            "employment_status": u["employment_status"],
            "employment_start_date": u.get("employment_start_date"),
            "employment_end_date": u.get("employment_end_date"),
            "last_login": u.get("last_login"),
            "mfa_status": u.get("mfa_status"),
            "mfa_method": u.get("mfa_method"),
            "is_service_account": u.get("is_service_account"),
            "account_type": u.get("account_type"),
            "roles": [self.role_by_id[rid]["role_name"] for rid in u.get("associated_roles", []) if rid in self.role_by_id],
            "apps": [self.app_by_id[aid]["name"] for aid in u.get("associated_apps", []) if aid in self.app_by_id],
            "groups": [self.group_by_id[gid]["name"] for gid in u.get("associated_groups", []) if gid in self.group_by_id],
        }

    def summary_counts(self) -> Dict[str, int]:
        return {
            "total_users": len(self.users),
            "inactive_90d": len(self.inactive_users(90)),
            "never_logged_in": len(self.never_logged_in_users()),
            "no_mfa": len(self.no_mfa_users()),
            "weak_mfa": len(self.weak_mfa_users()),
            "service_accounts": len(self.service_accounts()),
            "local_accounts": len(self.local_accounts()),
            "recently_joined_30d": len(self.recently_joined(30)),
            "partially_offboarded": len(self.partially_offboarded()),
        }
