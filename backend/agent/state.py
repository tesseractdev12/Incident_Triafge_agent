"""
Thin in-process signal map so HTTP handlers can pause/resume background agents.
Keys are incident_id, values are "pause" | "resume" | None.
"""

agent_flags: dict[int, str | None] = {}


def set_flag(incident_id: int, flag: str | None) -> None:
    agent_flags[incident_id] = flag


def get_flag(incident_id: int) -> str | None:
    return agent_flags.get(incident_id)


def clear_flag(incident_id: int) -> None:
    agent_flags.pop(incident_id, None)
