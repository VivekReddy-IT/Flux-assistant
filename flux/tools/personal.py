"""Personal productivity tools for daily planning and task management."""

from datetime import datetime, timedelta
from pathlib import Path
import json
import uuid
import re


TASKS_FILE = Path(__file__).resolve().parents[2] / "tasks.json"


def _load_tasks() -> list[dict]:
    if not TASKS_FILE.exists():
        return []
    try:
        return json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def _save_tasks(tasks: list[dict]) -> None:
    TASKS_FILE.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def _format_task(task: dict) -> str:
    status = "done" if task.get("done") else "open"
    priority = task.get("priority", "medium")
    due = task.get("due_date", "")
    due_suffix = f" | due: {due}" if due else ""
    return f"[{status}] ({priority}) {task.get('title', '')}{due_suffix} - id: {task.get('id', '')}"


def _parse_iso_date(value: str) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return None


def _parse_due_date(value: str) -> str:
    raw = value.strip()
    if not raw:
        return ""

    lower = raw.lower()
    now = datetime.now()
    if lower == "today":
        return now.strftime("%Y-%m-%d")
    if lower == "tomorrow":
        return (now + timedelta(days=1)).strftime("%Y-%m-%d")

    weekday_map = {
        "monday": 0,
        "tuesday": 1,
        "wednesday": 2,
        "thursday": 3,
        "friday": 4,
        "saturday": 5,
        "sunday": 6,
    }
    match = re.fullmatch(r"next\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)", lower)
    if match:
        target = weekday_map[match.group(1)]
        days_ahead = (target - now.weekday()) % 7
        days_ahead = 7 if days_ahead == 0 else days_ahead
        return (now + timedelta(days=days_ahead)).strftime("%Y-%m-%d")

    # Already a date string
    try:
        return datetime.strptime(raw, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return raw


def register(mcp):
    @mcp.tool()
    def build_daily_plan(
        priorities: list[str],
        available_hours: float = 6.0,
        include_breaks: bool = True,
    ) -> str:
        """Create a practical day plan from a list of priorities."""
        if not priorities:
            return "Please provide at least one priority to build a plan."

        if available_hours <= 0:
            return "Available hours must be greater than zero."

        slots = max(1, int(available_hours * 2))  # 30-minute slots
        per_priority = max(1, slots // len(priorities))
        now = datetime.now().strftime("%Y-%m-%d")

        lines = [f"Daily plan for {now} ({available_hours:.1f}h):"]
        for idx, item in enumerate(priorities, start=1):
            lines.append(f"{idx}. {item} - {per_priority * 30} minutes focus block")

        if include_breaks and len(priorities) > 1:
            lines.append("Add 10-minute breaks between major focus blocks.")

        lines.append("End with a 15-minute review: what moved forward and what is next.")
        return "\n".join(lines)

    @mcp.tool()
    def add_task(title: str, priority: str = "medium", due_date: str = "") -> str:
        """Add a task to local task storage."""
        if not title.strip():
            return "Task title cannot be empty."
        if priority not in {"low", "medium", "high"}:
            return "Priority must be one of: low, medium, high."

        tasks = _load_tasks()
        task = {
            "id": str(uuid.uuid4())[:8],
            "title": title.strip(),
            "priority": priority,
            "due_date": _parse_due_date(due_date),
            "done": False,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
        tasks.append(task)
        _save_tasks(tasks)
        return f"Task added: {_format_task(task)}"

    @mcp.tool()
    def list_tasks(status: str = "all") -> str:
        """List tasks by status: all, open, done."""
        if status not in {"all", "open", "done"}:
            return "Status must be one of: all, open, done."

        tasks = _load_tasks()
        if status == "open":
            tasks = [t for t in tasks if not t.get("done")]
        elif status == "done":
            tasks = [t for t in tasks if t.get("done")]

        if not tasks:
            return "No tasks found for that filter."

        lines = [f"Tasks ({status}):"]
        for task in tasks:
            lines.append(_format_task(task))
        return "\n".join(lines)

    @mcp.tool()
    def complete_task(task_id: str) -> str:
        """Mark a task as completed by id."""
        tasks = _load_tasks()
        for task in tasks:
            if task.get("id") == task_id:
                task["done"] = True
                task["completed_at"] = datetime.now().isoformat(timespec="seconds")
                _save_tasks(tasks)
                return f"Task completed: {_format_task(task)}"
        return f"No task found with id: {task_id}"

    @mcp.tool()
    def delete_task(task_id: str) -> str:
        """Delete a task by id."""
        tasks = _load_tasks()
        remaining = [t for t in tasks if t.get("id") != task_id]
        if len(remaining) == len(tasks):
            return f"No task found with id: {task_id}"
        _save_tasks(remaining)
        return f"Deleted task with id: {task_id}"

    @mcp.tool()
    def update_task(
        task_id: str,
        title: str = "",
        priority: str = "",
        due_date: str = "",
    ) -> str:
        """Update title, priority, or due date for a task."""
        tasks = _load_tasks()
        for task in tasks:
            if task.get("id") != task_id:
                continue

            if title.strip():
                task["title"] = title.strip()

            if priority:
                if priority not in {"low", "medium", "high"}:
                    return "Priority must be one of: low, medium, high."
                task["priority"] = priority

            if due_date:
                task["due_date"] = _parse_due_date(due_date)

            task["updated_at"] = datetime.now().isoformat(timespec="seconds")
            _save_tasks(tasks)
            return f"Task updated: {_format_task(task)}"

        return f"No task found with id: {task_id}"

    @mcp.tool()
    def set_task_priority(task_id: str, priority: str) -> str:
        """Set task priority quickly."""
        if priority not in {"low", "medium", "high"}:
            return "Priority must be one of: low, medium, high."
        return update_task(task_id=task_id, priority=priority)

    @mcp.tool()
    def search_tasks(query: str, status: str = "all") -> str:
        """Search tasks by title text and optional status filter."""
        if not query.strip():
            return "Please provide a search query."
        if status not in {"all", "open", "done"}:
            return "Status must be one of: all, open, done."

        tasks = _load_tasks()
        if status == "open":
            tasks = [t for t in tasks if not t.get("done")]
        elif status == "done":
            tasks = [t for t in tasks if t.get("done")]

        needle = query.lower().strip()
        matches = [t for t in tasks if needle in t.get("title", "").lower()]
        if not matches:
            return "No matching tasks found."

        lines = [f"Task matches for '{query}' ({status}):"]
        for task in matches:
            lines.append(_format_task(task))
        return "\n".join(lines)

    @mcp.tool()
    def task_overview() -> dict:
        """Return a quick tasks dashboard."""
        tasks = _load_tasks()
        open_tasks = [t for t in tasks if not t.get("done")]
        done_tasks = [t for t in tasks if t.get("done")]
        high_priority_open = [t for t in open_tasks if t.get("priority") == "high"]
        return {
            "total": len(tasks),
            "open": len(open_tasks),
            "done": len(done_tasks),
            "high_priority_open": len(high_priority_open),
        }

    @mcp.tool()
    def smart_task_briefing() -> str:
        """Generate a concise daily task briefing with suggested next actions."""
        tasks = _load_tasks()
        open_tasks = [t for t in tasks if not t.get("done")]
        if not open_tasks:
            return "You have no open tasks right now. Good time to add the next priority."

        today = datetime.now().date()
        high_priority_open = [t for t in open_tasks if t.get("priority") == "high"]
        due_soon = []
        overdue = []
        undated = []

        for task in open_tasks:
            due_raw = task.get("due_date", "")
            due_dt = _parse_iso_date(due_raw)
            if due_dt is None:
                undated.append(task)
                continue

            due_date = due_dt.date()
            delta_days = (due_date - today).days
            if delta_days < 0:
                overdue.append(task)
            elif delta_days <= 3:
                due_soon.append(task)

        suggestions = []
        # Prioritize: overdue -> due soon -> high priority -> undated
        for bucket in (overdue, due_soon, high_priority_open, undated, open_tasks):
            for task in bucket:
                if task not in suggestions:
                    suggestions.append(task)
                if len(suggestions) >= 3:
                    break
            if len(suggestions) >= 3:
                break

        lines = [
            f"Task briefing: {len(open_tasks)} open, {len(high_priority_open)} high-priority.",
            f"Overdue: {len(overdue)}. Due soon (next 3 days): {len(due_soon)}.",
        ]

        if suggestions:
            lines.append("Suggested next actions:")
            for idx, task in enumerate(suggestions, start=1):
                lines.append(f"{idx}. {_format_task(task)}")

        return "\n".join(lines)
