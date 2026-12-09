import pytest

from typing import Any
from pydantic_core import ErrorDetails
from pydantic import BaseModel, HttpUrl, ValidationError

from graphcrawl_ai.models.crawl_url.request_models.user_request import UrlExtractionRequest, QuickOption


class MockResponseSchema(BaseModel):
    foo: int
    bar: str
    baz: float

@pytest.fixture
def mock_response_schema_class():
    return MockResponseSchema

@pytest.fixture
def create_valid_url_extraction_model() -> UrlExtractionRequest:
    def factory(
        source: Any = HttpUrl("https://foo.bar"),
        prompt: Any = "this is an mock prompt",
        quick_option: Any = None,
        model: Any = "foo/bar",
        api_key: Any = None, 
        response_schema: Any | None = MockResponseSchema,
        llm_timeout: Any = 60,
        llm_retry: Any = 4,
        crawl_timeout: Any = 60,
        crawl_retry: Any = 4    
    ) -> UrlExtractionRequest:
        return UrlExtractionRequest(
            source=source,
            prompt=prompt,
            quick_option=quick_option,
            model=model,
            api_key=api_key,
            response_schema=response_schema,
            llm_timeout=llm_timeout,
            llm_retry=llm_retry,
            crawl_timeout=crawl_timeout,
            crawl_retry=crawl_retry
        )

    return factory


@pytest.fixture
def assert_url_extraction_errors():
    def do_assertions(
        errors: list[ErrorDetails],
        expected_err_type: str,
        field_names: tuple[str,...]
    ) -> None:
        loc_err_type_map = {
            error.get("loc"): error.get("type")
            for error in errors
        }

        assert len(errors) == len(field_names)

        for field_name in field_names:
            assert (field_name,) in loc_err_type_map
            assert loc_err_type_map[(field_name,)] == expected_err_type

    return do_assertions
