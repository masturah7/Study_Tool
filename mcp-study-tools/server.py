from mcp.server.fastmcp import FastMCP


mcp = FastMCP("Local MCP Study Tools")
MAX_TOPIC_LENGTH = 120


def _topic_error(topic: str) -> dict[str, object] | None:
    if not isinstance(topic, str) or not topic.strip():
        return {
            "ok": False,
            "error": {
                "code": "empty_topic",
                "message": "Please provide a topic so I can prepare study materials.",
            },
        }
    if len(topic.strip()) > MAX_TOPIC_LENGTH:
        return {
            "ok": False,
            "error": {
                "code": "topic_too_long",
                "message": f"Keep the topic to {MAX_TOPIC_LENGTH} characters or fewer.",
            },
        }
    return None


@mcp.tool()
def explain_topic(topic: str) -> dict[str, object]:
    """Return a structured, learner-friendly framework for understanding a topic."""
    error = _topic_error(topic)
    if error:
        return error

    clean_topic = topic.strip()
    return {
        "ok": True,
        "topic": clean_topic,
        "explanation": (
            f"To understand {clean_topic}, first define its key idea, then trace how it works, "
            "and finally connect it to a concrete example."
        ),
        "study_prompts": [
            f"What is the central idea of {clean_topic}?",
            f"What steps, causes, or parts make {clean_topic} work?",
            f"What is one example that shows {clean_topic} in practice?",
        ],
    }


@mcp.tool()
def create_study_plan(topic: str, days: int = 7) -> dict[str, object]:
    """Create a short study plan; the requested duration is limited to 1-14 days."""
    error = _topic_error(topic)
    if error:
        return error
    if isinstance(days, bool) or not isinstance(days, int):
        return {
            "ok": False,
            "error": {
                "code": "invalid_days",
                "message": "Study days must be a whole number between 1 and 14.",
            },
        }

    clean_topic = topic.strip()
    bounded_days = min(14, max(1, days))
    phases = ["Learn key ideas", "Work through examples", "Practice recall", "Review and self-test"]
    schedule = [
        {
            "day": day,
            "focus": phases[min((day - 1) * len(phases) // bounded_days, len(phases) - 1)],
            "task": f"Study {clean_topic} for 25 minutes, then write a brief recall note.",
        }
        for day in range(1, bounded_days + 1)
    ]
    return {
        "ok": True,
        "topic": clean_topic,
        "days": bounded_days,
        "requested_days": days,
        "adjusted": bounded_days != days,
        "schedule": schedule,
    }


@mcp.tool()
def generate_revision_checklist(topic: str) -> dict[str, object]:
    """Generate a reusable revision checklist for a topic."""
    error = _topic_error(topic)
    if error:
        return error

    clean_topic = topic.strip()
    return {
        "ok": True,
        "topic": clean_topic,
        "checklist": [
            f"I can define {clean_topic} without notes.",
            f"I can explain the key parts or steps of {clean_topic}.",
            f"I can give a correct example of {clean_topic}.",
            "I can answer one practice question and explain my reasoning.",
            f"I know which part of {clean_topic} to review next.",
        ],
    }


@mcp.resource("project://course-outline")
def course_outline() -> str:
    """Read-only example outline available to MCP clients."""
    return (
        "Local study outline\n"
        "1. Define the topic and vocabulary\n"
        "2. Explain its mechanisms or main ideas\n"
        "3. Apply the ideas to examples\n"
        "4. Review with retrieval practice"
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
