from pydantic import BaseModel, HttpUrl, Field, model_validator, field_validator, ValidationError, ConfigDict, ValidationInfo
from pydantic_core import InitErrorDetails
from enum import Enum
from typing import Optional, Literal, Any

from graphcrawl_ai.llm.prompts import summary, contacts, products
from graphcrawl_ai.models.crawl_url.response_models.llm_response import(
    UrlSummaryResponse,
    UrlContactsResponse,
    UrlProductsResponse
)

class QuickOption(str, Enum):
    """List of choices for quick information gathering."""

    SUMMARY = "summary"
    CONTACTS = "contacts"
    PRODUCTS = "products"

AvailableQuickOption = Literal["summary","contacts","products"]

class ConfigLLM(BaseModel):
    """A placeholder configuration template for controlling the AI model.

    This model is currently under development and will be used to manage internal 
    AI routing properties like names, API targets, and schema layouts.
    """
    model: str
    api: str
    response_model: type[BaseModel]
    

class UrlExtractionRequest(BaseModel):
    """
    The setup information sent by a user to start reading a website.

    This model holds the website link, what information to look for, 
    which AI provider to use, and settings for timing and retry preferences.

    Attributes:
        source: The link to the website you want to read.
        prompt: Your own written instructions on what to extract.
        quick_option: A ready-made choice for quick information gathering.
        model: The specific name of the AI model to run.
        api_key: The secret password or key needed to access the AI provider.
        response_schema: A custom format provided by the user to organize the final output.
        llm_timeout: How many seconds to wait for the AI to answer.
        llm_retry: How many times to try asking the AI again if it fails.
        crawl_timeout: How many seconds to wait for the webpage to load.
        crawl_retry: How many times to try loading the webpage again if it fails.
    """

    __module__ = "graphcrawl_ai"

    model_config = ConfigDict(str_strip_whitespace=True)

    source: HttpUrl = Field(
        ...,
        description="The link to the website you want to read."
    )
    prompt: str | None = Field(
        None,
        description="Your own written instructions on what to extract."
    )
    quick_option: QuickOption | None = Field(
        None,
        description="A ready-made choice for quick information gathering."
    )
    model: str = Field(
        ...,
        description="LLM model used for extraction"
    )
    api_key: Optional[str] = Field(
        ...,
        description="api key of the model"
    )
    response_schema: type[BaseModel] | None = Field(
        None,
        description="A custom format provided by the user to organize the final output."
    )
    llm_timeout: float = Field(
        30,
        gt=0,
        allow_inf_nan=False,
        description="How many seconds to wait for the AI to answer."
    )
    llm_retry: int = Field(
        3,
        ge=0,
        allow_inf_nan=False,
        description="How many times to try asking the AI again if it fails.",
    )
    crawl_timeout: float = Field(
        30,
        gt=0,
        allow_inf_nan=False,
        description="How many seconds to wait for the webpage to load."
    )
    crawl_retry: int = Field(
        3,
        ge=0,
        allow_inf_nan=False,
        description="How many times to try loading the webpage again if it fails."
    )

    @field_validator("source", mode="before")
    @classmethod
    def validate_non_empty_source(cls, value: str) -> str:
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError("'source' cannot be empty or whitespace only, please provide a valid url!")
        return value

    @field_validator("model", mode="before")
    @classmethod
    def validate_non_empty_model(cls, value: str) -> str:
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError("'model' cannot be empty or whitespace only, please provide a valid model name!")
        return value

    @field_validator("prompt", mode="after")
    @classmethod
    def validate_non_empty_prompt(cls, value: str | None) -> str | None:
        if isinstance(value, str) and not value.strip():
            raise ValueError("'prompt' cannot be empty or whitespace only, please provide a valid prompt!")
        return value

    @field_validator(
        "llm_timeout",
        "llm_retry",
        "crawl_timeout",
        "crawl_retry",
        mode="before"
    )
    @classmethod
    def reject_bool_for_timeout_and_retry_fields(cls, value: Any, info: ValidationInfo) -> Any:
        field_name = info.field_name
        expected_data_type = "float" if "timeout" in field_name else "int"
        if isinstance(value, bool):
            raise ValueError(
                f"'{field_name}' expected a valid {expected_data_type} but received '{value}', "
                "try again with a valid data type!"
                )
        return value

    @field_validator("api_key", mode="after")
    @classmethod
    def validate_non_empty_api_key_when_given(cls, value: Any) -> Any:
        if isinstance(value, str) and not value.strip():
            raise ValueError(
                "'api_key' passed through parameter and got empty key, "
                "please try again with 'env' or pass in the valid non-empty key!"
            )
        return value
    
    @model_validator(mode="wrap")
    @classmethod
    def validate_response_schema(cls, value: dict, handler):
        if not isinstance(value, dict):
            return handler(value)
        
        prompt: str | None = value.get("prompt")
        quick_option: QuickOption | None = value.get("quick_option")
        response_schema: type[BaseModel] | None = value.get("response_schema")

        #list for collecting pydantic's error and custom error
        all_errors: list = []

        def format_new_error(
            _type: str = "value_error",
            _loc: tuple[str | int, ...] = (),
            _input: Any = None,
            _ctx: dict[str, Any] | None = None
        ) -> InitErrorDetails:
            error: InitErrorDetails = {
                "type": _type,
                "loc": _loc,
                "input": _input
            }
            if _ctx is not None:
                error["ctx"] = _ctx
            return error

        try:
            result = handler(value)
        except ValidationError as exc:
            for error in exc.errors():
                _type = error.get("type")
                _loc = error.get("loc")
                _input = error.get("input")
                _ctx = error.get("ctx")
                new_error = format_new_error(
                    _type=_type,
                    _loc=_loc,
                    _input=_input,
                    _ctx=_ctx
                )
                all_errors.append(new_error)

        if prompt is None and quick_option is None:
            new_error = format_new_error(
                _loc=("prompt",),
                _input=prompt,
                _ctx={
                    "error": ValueError(
                        "Both 'prompt' and 'quick_option' are missing. "
                        "You must provide at least one of these to instruct the AI."
                    )
                }
            )
            all_errors.append(new_error)


        if prompt is not None:
            if response_schema is None:
                new_error = format_new_error(
                    _loc=("response_schema",),
                    _input=response_schema,
                    _ctx={
                        "error": ValueError(
                            "'response_schema' cannot be empty, please provide a valid pydantic schema for response model!"
                        )
                    }
                )
                all_errors.append(new_error)

            if isinstance(response_schema, type):
                if response_schema is BaseModel:
                    new_error = format_new_error(
                        _loc=("response_schema",),
                        _input=response_schema,
                        _ctx={
                            "error": ValueError(
                                "response_schema must be a subclass of BaseModel, not BaseModel itself!"
                            )
                        }
                    )
                    all_errors.append(new_error)



        if all_errors:
            raise ValidationError.from_exception_data(
                title="UrlExtractionRequest",
                line_errors=all_errors
            )
        return result

    @model_validator(mode='after')
    def resolve_quick_option_and_prompt(self):
        if self.quick_option and not self.prompt:
            match self.quick_option:
                case QuickOption.SUMMARY:
                    self.prompt = summary
                    self.response_schema = UrlSummaryResponse
                case QuickOption.CONTACTS:
                    self.prompt = contacts
                    self.response_schema = UrlContactsResponse
                case QuickOption.PRODUCTS:
                    self.prompt = products
                    self.response_schema = UrlProductsResponse
        return self
