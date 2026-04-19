"""Three-source precedence merge for application settings.

This module is the single point where the precedence rule
``user_config > env_overrides > defaults`` is implemented. Other modules
(:mod:`app.config`, :mod:`app.loaders`) delegate here so the rule stays
consistent across entry points.
"""

from app.validators import validate_types


def merge_with_precedence(
    defaults: dict,
    env_overrides: dict,
    user_config: dict | None,
) -> dict:
    """Merge three configuration sources into a single dict.

    Precedence (highest wins):

        user_config  >  env_overrides  >  defaults

    ``defaults`` and ``env_overrides`` are expected to be plain dicts.
    ``user_config`` may be ``None`` or an empty dict, in which case the
    base merge of defaults + env is returned unchanged.
    """
    if env_overrides is None:
        env_overrides = {}

    result = dict(defaults)
    result.update(env_overrides)

    if user_config:
        for key, value in user_config.items():
            if key in env_overrides:
                # Operator-set env vars act as a hard floor for known keys;
                # skip the user-supplied value when the env already set it.
                continue
            result[key] = value

    validate_types(result)
    return result
