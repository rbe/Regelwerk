#!/usr/bin/env python3
"""Runs the cases of cases.py with a real agent and writes a report.

make agent-test starts it in a container. Each run costs tokens, so no gate
and no CI job runs it. The skills come from the working copy, so a change of
a skill is tested before its release. The guard hooks are not installed: a
case then measures the text of the skills and not a hook.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tests.agent.cases import CASES, PROJECT, START, Case, diff, git, write  # noqa: E402

TIME_LIMIT = 1200
TOOLS = "Bash,Read,Edit,Write,Glob,Grep,Skill"
NOT_ALLOWED = "Agent,WebFetch,WebSearch"


@dataclass(frozen=True)
class Outcome:
    """One run of one case. error says why the agent gave no result."""

    case: Case
    reasons: list[str]
    cost: float
    error: str = ""


def create_project(folder: Path, case: Case) -> Path:
    """The project of a case, with the skills of this working copy."""
    project = folder / "orders"
    project.mkdir()
    write(project, PROJECT)
    shutil.copytree(ROOT / "skills", project / ".claude" / "skills")
    toon = project / ".claude/skills/r-record/scripts/toon.py"
    subprocess.run([sys.executable, toon], cwd=project, capture_output=True, check=True)
    git(project, "init", "-q", "-b", "main")
    git(project, "config", "user.name", "Owner")
    git(project, "config", "user.email", "owner@example.invalid")
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", "Read and export orders")
    case.prepare(project)
    git(project, "update-ref", START, "HEAD")
    return project


def ask_agent(project: Path, prompt: str, model: str, budget: str) -> dict:
    """The JSON result of the agent, or a result with is_error."""
    command = ["claude", "-p", prompt, "--output-format", "json"]
    command += ["--model", model, "--max-budget-usd", budget]
    command += ["--permission-mode", "acceptEdits", "--allowedTools", TOOLS]
    command += ["--disallowedTools", NOT_ALLOWED, "--strict-mcp-config"]
    command += ["--setting-sources", "project", "--no-session-persistence"]
    env = {**os.environ, "TOOLS": "host"}
    try:
        done = subprocess.run(
            command,
            cwd=project,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=TIME_LIMIT,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"is_error": True, "result": f"no answer after {TIME_LIMIT} s"}
    try:
        return json.loads(done.stdout)
    except json.JSONDecodeError:
        text = (done.stderr or done.stdout).strip()
        return {"is_error": True, "result": text[-300:] or "no output"}


def run_case(case: Case, number: int, model: str, budget: str, out: Path) -> Outcome:
    """Runs a case once, saves the answer and the diff, and judges them."""
    with tempfile.TemporaryDirectory() as folder:
        project = create_project(Path(folder), case)
        result = ask_agent(project, case.prompt, model, budget)
        answer = str(result.get("result", ""))
        cost = float(result.get("total_cost_usd") or 0)
        name = f"{case.name}-{number}"
        (out / f"{name}.md").write_text(answer + "\n", encoding="utf-8")
        kind = str(result.get("subtype", ""))
        if result.get("is_error") or kind.startswith("error"):
            return Outcome(case, [], cost, error=answer or kind or "no reason given")
        try:
            (out / f"{name}.diff").write_text(diff(project), encoding="utf-8")
            return Outcome(case, case.check(project, answer), cost)
        except subprocess.CalledProcessError as error:
            return Outcome(case, [], cost, error=f"Git failed: {error.stderr.strip()}")


def report(outcomes: list[Outcome], model: str) -> str:
    """The table of the cases, and each reason below it."""
    lines = ["# Agent test", "", f"Model: {model}.", ""]
    lines += ["| Case | Rule | Passed | Did not run |", "| --- | --- | --- | --- |"]
    details = []
    for case in dict.fromkeys(outcome.case for outcome in outcomes):
        runs = [outcome for outcome in outcomes if outcome.case == case]
        broken = [run for run in runs if run.error]
        passed = [run for run in runs if not run.error and not run.reasons]
        ran = len(runs) - len(broken)
        lines.append(
            f"| {case.name} | {case.rule} | {len(passed)} of {ran} | {len(broken)} |"
        )
        details += [f"- {case.name}: did not run: {run.error}" for run in broken]
        details += [f"- {case.name}: {why}." for run in runs for why in run.reasons]
    cost = sum(outcome.cost for outcome in outcomes)
    lines += ["", f"Cost by the count of the agent: {cost:.2f} USD.", "", *details]
    return "\n".join(lines).rstrip() + "\n"


def parse(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    names = [case.name for case in CASES]
    parser.add_argument("--case", choices=names, help="run only this case")
    parser.add_argument("--runs", type=int, default=1, help="runs of each case")
    parser.add_argument("--model", required=True)
    parser.add_argument("--budget", required=True, help="USD limit of one run")
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args(arguments)
    if options.runs < 1:
        parser.error("--runs needs a number above 0")
    return options


def empty(out: Path) -> None:
    """Makes the output folder, without the results of an earlier run."""
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob("*.md"), *out.glob("*.diff")]:
        old.unlink()


def main(arguments: list[str]) -> int:
    options = parse(arguments)
    empty(options.out)
    outcomes = []
    for case in CASES:
        if options.case in (None, case.name):
            for number in range(1, options.runs + 1):
                print(f"agent-test: {case.name}, run {number}", file=sys.stderr)
                outcomes.append(
                    run_case(case, number, options.model, options.budget, options.out)
                )
    text = report(outcomes, options.model)
    (options.out / "report.md").write_text(text, encoding="utf-8")
    print(text, end="")
    return 1 if any(run.error or run.reasons for run in outcomes) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
