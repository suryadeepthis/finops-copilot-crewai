from typing import Optional, List
from pydantic import BaseModel
from crewai import Agent, Crew, Process, Task
from .tools.cost_tools import CostDiffTool
from .tools.policy_guard import PolicyGuardTool
from .simple_tools import DirectoryReadTool, DirectorySearchTool, FileReadTool
from .llm_config import build_llm

class DetectorOutput(BaseModel):
    cloud: str
    service: str
    region: Optional[str] = None
    impact_usd: Optional[float | str] = None
    change_pct: Optional[float | str] = None
    root_cause_hypothesis: str
    evidence: List[str]
    blast_radius: Optional[str] = None

def build_crew() -> Crew:
    """Plain Crew builder with explicit LLM (Ollama/OpenAI via env)."""
    llm = build_llm()

    # ---- Tools ----
    policy_rag = DirectorySearchTool()
    policy_read = DirectoryReadTool()
    file_read = FileReadTool()
    cost_diff = CostDiffTool()
    guard = PolicyGuardTool()

    # ---- Agents ----
    detector = Agent(
        role="FinOps Detector",
        goal=(
            "Assess anomaly scope and impact. Identify likely drivers (service, region, tag, SKU). "
            "Explain the spike clearly for business stakeholders."
        ),
        backstory="You are a pragmatic FinOps analyst who quickly turns cost data into clear hypotheses.",
        tools=[cost_diff],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    planner = Agent(
        role="FinOps Remediation Planner",
        goal=(
            "Propose a safe, step-by-step remediation plan referencing runbooks in data/policies. "
            "Include reversible actions (budgets, schedules, rightsizing, tagging fixes)."
        ),
        backstory="You use cloud-native controls across AWS/GCP/Azure and prefer least-privilege changes.",
        tools=[policy_rag, policy_read, guard],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    qa = Agent(
        role="QA & Compliance Reviewer",
        goal=(
            "Validate the plan is safe and compliant. Red-flag risky IAM or blanket deletes. "
            "Finalize a Markdown summary + JSON payload for tracking."
        ),
        backstory="You enforce change control and security best practices.",
        tools=[guard, file_read],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    # ---- Tasks ----
    analyze_anomaly = Task(
        description=(
            "Analyze this cost anomaly. Use any provided cost snippets/metadata to identify patterns.\n"
            "Return a compact JSON with keys:\n"
            "{ cloud, service, region, impact_usd, change_pct, root_cause_hypothesis, evidence[], blast_radius }\n\n"
            "Anomaly:\n----\n{anomaly_text}\n\n"
            "Recent Costs (truncated):\n----\n{cost_snippet}\n"
        ),
        expected_output="DetectorOutput JSON",
        output_json=DetectorOutput,   # Pydantic schema class
        agent=detector,
        llm=llm,                      # <-- important
    )

    propose_fix = Task(
        description=(
            "Using the detector JSON and the local runbooks directory ('data/policies'), "
            "draft a step-by-step remediation plan in Markdown. Cite runbook filename(s). "
            "Include concrete console/CLI/IaC actions where useful, fenced in ``` blocks. "
            "Keep it minimal-risk and reversible."
        ),
        expected_output="A Markdown action plan with steps and rollback notes.",
        agent=planner,
        llm=llm,                      # <-- important
    )

    finalize_summary = Task(
        description=(
            "Review the remediation plan using the PolicyGuard tool. Produce two artifacts:\n"
            "1) Markdown summary for a Slack/Jira comment\n"
            "2) JSON payload for tracking updates:\n"
            "{ owner_group, status, tags[], next_actions[] }\n"
        ),
        expected_output="(1) Markdown summary\n(2) JSON payload",
        agent=qa,
        output_file="outputs/summary.md",
        llm=llm,                      # <-- important
    )

    return Crew(
        agents=[detector, planner, qa],
        tasks=[analyze_anomaly, propose_fix, finalize_summary],
        process=Process.sequential,
        verbose=True,
        planning=False,   # if this still triggers OpenAI, set to False
        llm=llm,         # <-- critical: planner uses Ollama too
    )
