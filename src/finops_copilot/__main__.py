import argparse, json, time, pathlib
from dotenv import load_dotenv
from .crew import build_crew
import os

def main():
    load_dotenv()
    
    os.environ.setdefault("OTEL_SDK_DISABLED", "true")
    os.environ["PROVIDER"] = os.environ.get("PROVIDER", "ollama")
    os.environ["OLLAMA_MODEL"] = os.environ.get("OLLAMA_MODEL", "llama3.2:1b")
    os.environ["OPENAI_API_KEY"] = "ollama"
    os.environ["OPENAI_BASE_URL"] = "http://127.0.0.1:11434/v1"
    os.environ["OPENAI_MODEL"] = os.environ["OLLAMA_MODEL"]

    parser = argparse.ArgumentParser(description="FinOps Copilot (CrewAI)")
    parser.add_argument("--anomaly-id", type=int, required=True, help="ID in data/anomalies/anomalies.json")
    args = parser.parse_args()

    anomalies_path = pathlib.Path(__file__).resolve().parents[2] / "data" / "anomalies" / "anomalies.json"
    anomalies = json.loads(anomalies_path.read_text(encoding="utf-8"))
    anomaly = next((a for a in anomalies if a["id"] == args.anomaly_id), None)
    if not anomaly:
        raise SystemExit(f"Anomaly {args.anomaly_id} not found")

    crew = build_crew()

    inputs = {
        "anomaly_text": f'{anomaly["title"]}\n\n{anomaly["text"]}',
        "cost_snippet": anomaly.get("cost_snippet", ""),
    }
    result = crew.kickoff(inputs=inputs)

    outdir = pathlib.Path.cwd() / "outputs"
    outdir.mkdir(exist_ok=True)
    ts = time.strftime("%Y%m%d-%H%M%S")
    outfile = outdir / f"anomaly-{args.anomaly_id}-{ts}.txt"
    outfile.write_text(str(result), encoding="utf-8")
    print(f"\nSaved output to {outfile}\n")

if __name__ == "__main__":
    main()
