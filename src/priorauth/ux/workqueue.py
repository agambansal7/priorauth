from __future__ import annotations


def summarize_workqueue(items: list[dict]) -> dict:
    return {
        "total": len(items),
        "ready": sum(1 for i in items if i.get("workflow_status") == "ready"),
        "draft": sum(1 for i in items if i.get("workflow_status") == "draft"),
    }
