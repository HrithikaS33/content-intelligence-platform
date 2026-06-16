from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class WorkflowTask:
    task_id: str
    command: list[str]
    description: str


def workflow_tasks() -> list[WorkflowTask]:
    python = sys.executable
    return [
        WorkflowTask(
            task_id="generate_engagement_data",
            command=[python, "src/content_intelligence/generate_synthetic_data.py", "--output", "data/generated"],
            description="Create sample title, region, viewing, cost, and marketing datasets.",
        ),
        WorkflowTask(
            task_id="generate_historical_launches",
            command=[
                python,
                "src/content_intelligence/generate_historical_launches.py",
                "--output",
                "data/generated/historical_launches.csv",
                "--rows",
                "500",
            ],
            description="Create historical launches with labels for launch success training.",
        ),
        WorkflowTask(
            task_id="train_launch_model",
            command=[
                python,
                "src/content_intelligence/train_launch_success_model.py",
                "--input",
                "data/generated/historical_launches.csv",
                "--output",
                "models/launch_success_model.json",
                "--threshold",
                "0.55",
            ],
            description="Train the launch success model and write a JSON model artifact.",
        ),
        WorkflowTask(
            task_id="run_data_quality",
            command=[python, "src/content_intelligence/data_quality.py"],
            description="Validate generated data, metric contracts, and model artifact quality.",
        ),
        WorkflowTask(
            task_id="build_scorecard",
            command=[python, "src/content_intelligence/build_scorecard.py"],
            description="Publish a stakeholder-friendly title performance scorecard.",
        ),
        WorkflowTask(
            task_id="run_tests",
            command=[python, "-m", "unittest", "discover", "-s", "tests"],
            description="Run unit and service tests.",
        ),
    ]


def print_plan(tasks: list[WorkflowTask]) -> None:
    print("Content Intelligence Workflow")
    for index, task in enumerate(tasks, start=1):
        print(f"{index}. {task.task_id}: {task.description}")
        print(f"   command: {' '.join(task.command)}")


def run_tasks(tasks: list[WorkflowTask]) -> None:
    for task in tasks:
        print(f"\n==> {task.task_id}")
        subprocess.run(task.command, cwd=PROJECT_ROOT, check=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true", help="Execute the workflow instead of printing the plan.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    tasks = workflow_tasks()
    if args.run:
        run_tasks(tasks)
    else:
        print_plan(tasks)


if __name__ == "__main__":
    main()
