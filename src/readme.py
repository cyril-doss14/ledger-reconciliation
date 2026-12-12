"""Refresh the README using measured run artifacts."""
import json
import re
from pathlib import Path

def make_chart(m, target):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    labels, values, ylabel = ([x["planted"].replace("_", " ") for x in m["planted_check"]],[x["caught"] for x in m["planted_check"]],"Detected breaks")
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.bar(labels, values, color="#256c90")
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", labelrotation=15)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(target, dpi=140)
    plt.close(fig)



def update_section(text, marker, body):
    start, end = (f"<!-- {marker}:{edge} -->" for edge in ("START", "END"))
    if start not in text or end not in text:
        return text
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{body.strip()}\n{end}{tail}"


def put_results(markdown, readme=Path("README.md")):
    if not readme.exists():
        return
    metrics = readme.parent / "results" / "metrics.json"
    s = readme.read_text(encoding="utf-8")
    detail = re.sub(r"^### (Results[^\n]*|Decision memo:[^\n]*)\n+", "", markdown.strip())
    detail = re.sub(r"^!\[[^\n]*\]\(results/[^\n]+\)\s*$", "", detail, flags=re.MULTILINE)
    if metrics.exists():
        m = json.loads(metrics.read_text(encoding="utf-8"))
        rows = [("Synthetic ledger rows", f"{m['ledger_rows']:,}"), ("Synthetic report rows", f"{m['report_rows']:,}"), ("Seeded breaks detected", f"{sum(x['caught'] for x in m['planted_check'])}/{sum(x['planted_count'] for x in m['planted_check'])}")]
        table = "| Metric | Value |\n|---|---:|\n" + "\n".join(f"| {key} | {value} |" for key, value in rows)
        s = update_section(s, "KEY", table)
        make_chart(m, metrics.parent / "breaks.png")
    readme.write_text(update_section(s, "RESULTS", detail), encoding="utf-8")
