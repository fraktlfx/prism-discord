from .convert_image_sequence import check_conversion
from .logging import log_and_print
from .ae_utils import resolve_aftereffects_output, get_aftereffects_frame_data
from .deadline_submission import deadline_submission_script

__all__ = [
    "check_publish_options",
    "check_deadline_option",
    "check_conversion",
    "get_state_data",
    "log_and_print",
    "resolve_aftereffects_output",
    "get_aftereffects_frame_data",
    "deadline_submission_script",
]


def __getattr__(name):
    if name in {"check_publish_options", "check_deadline_option"}:
        from .publish_options import check_deadline_option, check_publish_options

        return {
            "check_publish_options": check_publish_options,
            "check_deadline_option": check_deadline_option,
        }[name]

    if name == "get_state_data":
        from .initial_state_data import get_state_data

        return get_state_data

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
