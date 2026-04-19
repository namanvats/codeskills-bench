"""Time-free helpers shared across the scheduler package."""


def build_job_name(prefix: str, job_id: int) -> str:
    return f"{prefix}-{job_id:04d}"


def format_interval(minutes: int) -> str:
    if minutes < 60:
        return f"{minutes}m"
    hours, rem = divmod(minutes, 60)
    return f"{hours}h{rem:02d}m"
