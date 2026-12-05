"""Named errors, and the one place that decides what the user sees for each."""

from app.config import settings


class AppError(Exception):
    """Base class for every error this app raises on purpose."""


class EmptyAdvert(AppError):
    """The user pressed Translate with nothing in the box."""


class InputTooLong(AppError):
    """The advert is longer than we allow."""


class ModelUnavailable(AppError):
    """The model call failed, timed out, or there is no API key."""


class BadModelOutput(AppError):
    """The model replied, but not with the JSON shape we asked for."""


# Each error maps to exactly one HTTP status and one friendly message.
# The internal details stay in the server; the user only sees these messages.
ERROR_RESPONSES: dict[type[AppError], tuple[int, str]] = {
    EmptyAdvert: (400, "Please paste a job advert first."),
    InputTooLong: (
        413,
        f"That advert is too long. Please paste under {settings.max_advert_chars:,} characters.",
    ),
    ModelUnavailable: (
        503,
        "The AI model is not available right now. You can view a saved example instead.",
    ),
    BadModelOutput: (
        502,
        "The AI model gave an answer we could not read. Try again, or view a saved example.",
    ),
}


def error_response(error: AppError) -> tuple[int, str]:
    """Look up the HTTP status and user-friendly message for an error."""
    return ERROR_RESPONSES[type(error)]
