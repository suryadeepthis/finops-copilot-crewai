from typing import List, Dict
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
import re, json
from collections import defaultdict

class CostDiffInput(BaseModel):
    cost_snippet: str = Field(..., description="Recent cost lines, one per day/SKU, like '2025-08-10 BigQuery Query (OnDemand) $1,090'")

class CostDiffTool(BaseTool):
    name: str = 'cost_diff_analyzer'
    description: str = 'Parse recent cost lines and compute simple deltas.'
    args_schema: type[BaseModel] = CostDiffInput
    def _run(self, cost_snippet: str) -> str:
        lines = [l.strip() for l in cost_snippet.splitlines() if l.strip()]
        rows = []
        for ln in lines:
            m = re.match(r"(\d{4}-\d{2}-\d{2})\s+(.+?)\s+\((.+?)\)\s+\$(\d[\d,\.]+)", ln)
            if m:
                dt, svc, sku, amt = m.groups()
                rows.append({'date': dt, 'service': svc, 'sku': sku, 'amount': float(amt.replace(',',''))})
        deltas = []
        if len(rows) >= 2:
            prev = rows[-2]['amount']; curr = rows[-1]['amount']
            change = curr - prev; pct = (change/prev*100.0) if prev else None
            deltas.append({'current': curr, 'previous': prev, 'change': change, 'pct': pct})
        return json.dumps({'rows': rows, 'deltas': deltas})
