from typing import List, Dict
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
import json, re

RISKY = [
    r"iam:.*\*",
    r"roles/owner",
    r"delete\s+.*\s+--all",
    r"Remove-.*ResourceGroup\s",
]

class GuardInput(BaseModel):
    plan_md: str = Field(..., description="Markdown text that may contain console/CLI/IaC snippets in ``` blocks.")

class PolicyGuardTool(BaseTool):
    name: str = 'policy_guard'
    description: str = 'Flags wildcard IAM/owner roles and blanket deletes.'
    args_schema: type[BaseModel] = GuardInput
    
    def _run(self, plan_md: str) -> str:
        risky = [r'iam:.*\*', r'roles/owner', r'delete\s+.*\s+--all']
        findings = []
        for patt in risky:
            for m in re.finditer(patt, plan_md, flags=re.I):
                findings.append({'pattern': patt, 'match': m.group(0)})
        return json.dumps({'violations': findings, 'status': 'blocked' if findings else 'ok'})
