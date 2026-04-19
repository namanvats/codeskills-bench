"""Built-in default values for retry configuration."""


DEFAULT_MAX_ATTEMPTS: int = 3

DEFAULT_ADAPTIVE_POLICY: dict = {
    "max_attempts": 5,
    "backoff": "exponential",
    "jitter": 0.1,
}
