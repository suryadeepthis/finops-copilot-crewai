# FinOps Copilot – CrewAI Multi‑Agent Cost Anomaly Investigator

FinOps Copilot is an AI-powered assistant for **cloud cost anomaly detection** and **remediation planning**.  
It uses [CrewAI]for multi-agent orchestration and integrates with [Ollama](https://ollama.ai/) for running LLMs locally.

---

## Features
- Detects cost anomalies in cloud services (AWS, GCP, Azure)
- Identifies possible root causes with evidence
- Suggests **safe, reversible remediation plans**
- Validates changes for compliance and security
- Runs fully locally with **Ollama**

---

## Prerequisites
Before running the project, make sure you have:
- **Python 3.10+**
- **[Ollama](https://ollama.ai/)** installed and running
- Git installed
- `virtualenv` (Recommended)

---

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/finops-copilot-crewai.git
   cd finops-copilot-crewai
