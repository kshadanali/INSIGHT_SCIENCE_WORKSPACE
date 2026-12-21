"""Task tracking manager for scientific research workflows.

Supports three validated task statuses:
- "Pending"
- "In Progress"
- "Completed"
"""

from collections import Counter
from typing import Optional

VALID_STATUSES = ("Pending", "In Progress", "Completed")


def validate_status(status: str) -> str:
    """Verify that a task status is one of the allowed workflow values."""
    if status not in VALID_STATUSES:
        allowed = ", ".join(VALID_STATUSES)
        raise ValueError(f"Invalid task status '{status}'. Allowed values: {allowed}")
    return status


class TaskManager:
    """Manages research tasks, status transitions, and completion summaries."""

    def __init__(self, tasks: Optional[list[dict[str, object]]] = None) -> None:
        self._tasks: list[dict[str, object]] = []
        if tasks:
            for item in tasks:
                self.add_task(
                    task_id=str(item["task_id"]),
                    title=str(item["title"]),
                    owner=str(item.get("owner", "Unassigned")),
                    status=str(item.get("status", "Pending")),
                    priority=str(item.get("priority", "Medium")),
                    due_date=str(item.get("due_date", "")),
                    notes=str(item.get("notes", "")),
                )

    def add_task(
        self,
        task_id: str,
        title: str,
        owner: str = "Unassigned",
        status: str = "Pending",
        priority: str = "Medium",
        due_date: str = "",
        notes: str = "",
    ) -> dict[str, object]:
        """Add a new unique task to the tracker."""
        validate_status(status)
        if any(t["task_id"] == task_id for t in self._tasks):
            raise ValueError(f"Task ID '{task_id}' already exists.")

        task: dict[str, object] = {
            "task_id": task_id,
            "title": title,
            "owner": owner,
            "status": status,
            "priority": priority,
            "due_date": due_date,
            "notes": notes,
        }
        self._tasks.append(task)
        return task

    def get_task(self, task_id: str) -> dict[str, object]:
        """Find and return a task dictionary by its ID."""
        for task in self._tasks:
            if task["task_id"] == task_id:
                return task
        raise KeyError(f"Task ID '{task_id}' not found.")

    def update_status(
        self, task_id: str, new_status: str, note: Optional[str] = None
    ) -> dict[str, object]:
        """Update a task's status (and optionally append a brief note)."""
        validate_status(new_status)
        task = self.get_task(task_id)
        task["status"] = new_status
        if note:
            existing_notes = str(task.get("notes", "")).strip()
            task["notes"] = f"{existing_notes} | {note}".strip(" |")
        return task

    def list_tasks(self, status: Optional[str] = None) -> list[dict[str, object]]:
        """Return all tasks, optionally filtered by status."""
        if status is not None:
            validate_status(status)
            return [t for t in self._tasks if t["status"] == status]
        return list(self._tasks)

    def get_progress_summary(self) -> dict[str, int | float]:
        """Return counts by status and overall completion percentage."""
        counts = Counter(str(t["status"]) for t in self._tasks)
        total = len(self._tasks)
        completed = counts.get("Completed", 0)
        completion_pct = round((completed / total) * 100.0, 1) if total else 0.0

        return {
            "total_tasks": total,
            "pending": counts.get("Pending", 0),
            "in_progress": counts.get("In Progress", 0),
            "completed": completed,
            "completion_pct": completion_pct,
        }

    def to_list(self) -> list[dict[str, object]]:
        """Export tasks as a JSON-serializable list of dictionaries."""
        return list(self._tasks)


def main() -> None:
    """Quick standalone demonstration of TaskManager."""
    manager = TaskManager()
    manager.add_task("T-01", "Collect raw experiment CSV", owner="Asha", status="Completed")
    manager.add_task("T-02", "Clean missing values", owner="Ben", status="In Progress")
    manager.add_task("T-03", "Review final PDF report", owner="Chitra", status="Pending")

    print("=== Initial Progress ===")
    print(manager.get_progress_summary())

    # Transition T-02 to Completed
    manager.update_status("T-02", "Completed", note="Verified zero missing cells")
    print("\n=== Updated Progress ===")
    print(manager.get_progress_summary())

    print("\n=== Completed Tasks ===")
    for task in manager.list_tasks(status="Completed"):
        print(f"  - [{task['task_id']}] {task['title']} ({task['owner']})")


if __name__ == "__main__":
    main()
