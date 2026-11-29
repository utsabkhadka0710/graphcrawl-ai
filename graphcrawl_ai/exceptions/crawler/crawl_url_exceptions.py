from abc import ABC
from pydantic import ValidationError
from copy import deepcopy
from typing import Any

class CrawlError(Exception, ABC):
    """
    Base class for all exceptions related to the 'crawl_url()' feature.
    
    All custom crawler errors should inherit from this class to allow for 
    uniform error handling across the library.
    """
    __module__ = 'graphcrawl_ai'
    pass

class UrlMissingError(CrawlError):
    """
    Raised when the required 'source' (URL) parameter is missing or empty.

    Action: Ensure a valid URL string is passed to the 'source' argument.
    """
    __module__ = "graphcrawl_ai"
    def __init__(self, message: any = None):
        if message is None:
            message = (
                "'source' is missing or empty in crawl_url(). "
                "Expected usage: crawl_url(source='https://example.com', ...)"
            )
        super().__init__(message)

class PromptMissingError(CrawlError):
    """
    Raised when both 'prompt' and 'quick_option' arguments are missing or empty.

    Action: Provide either a custom string for 'prompt' or select a valid 
    'quick_option' to define the extraction goals.
    """
    __module__ = "graphcrawl_ai"
    def __init__(self, message: any = None):
        if message is None:
            message = (
                "Both 'prompt' and 'quick_option' are missing. "
                "You must provide at least one of these to instruct the AI."
            )
        super().__init__(message)

class ResponseSchemaMissingError(CrawlError):
    """The formatting layout template for your custom prompt is missing or wrong.

    This error happens when you provide your own custom extraction prompt but 
    forget to include a valid Pydantic template model to guide the layout of the AI's response.
    """
    __module__ = "graphcrawl_ai"
    def __init__(self, message: any = None):
        if message is None:
            message = (
                f"The 'response_schema' is missing/empty or invalid schema provided. "
                f"Expected a Pydantic model/schema, please try again with a valid Pydantic model/schema."
            )
        super().__init__(message)

class InvalidDataError(CrawlError):
    """
    Raised when data validation fails and a validation error needs to be
    translated into GraphCrawl's public exception interface.

    This exception normalizes the underlying validation errors into
    structured details and provides a human-readable error message.

    Args:
        exc (ValidationError): The original Pydantic validation error.
        message (str | None): An optional custom message describing the
            validation failure. Defaults to "Invalid data provided!".

    Attributes:
        details (tuple[dict[str, Any], ...]): Normalized validation errors.
            Each dictionary contains:
                - err_type: The type of validation error.
                - field_location: The location of the invalid data.
                - err_msg: A human-readable description of the error.
    """
    __module__ = "graphcrawl_ai"
    def __init__(self, exc: ValidationError, message: str | None = None):

        if not isinstance(exc, ValidationError):
            raise TypeError(
                f"Expected ValidationError, got {type(exc).__name__}"
            )
        
        self._details = tuple(
            {
                "err_type": error["type"],
                "field_location": tuple(error["loc"]),
                "err_msg": error["msg"]
            }
            for error in exc.errors(include_url=False)
        )

        if message is None:
            message = "Invalid data provided!"

        super().__init__(self._format_message(message))

    def _format_message(self, message):
        if not self._details:
            return message

        formatted_error = []

        for detail in self._details:
            location = detail["field_location"]
            field_name = ".".join(str(field) for field in location) or "<root>"

            formatted_error.append(
                f"{field_name}\n  {detail["err_msg"]}"
            )

        return f"{message}\n" + "\n".join(formatted_error)

    @property
    def details(self) -> tuple[dict[str, Any],...]:
        return deepcopy(self._details)
