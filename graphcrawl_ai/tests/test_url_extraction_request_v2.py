import pytest

from pydantic import BaseModel, HttpUrl, ValidationError

from graphcrawl_ai.models.crawl_url.request_models.user_request import UrlExtractionRequest, QuickOption


class MockResponseSchema(BaseModel):
    foo: int
    bar: str
    baz: float


def create_valid_url_extraction_model(
    source: HttpUrl | str = HttpUrl("https://foo.bar"),
    prompt: str | None = "this is an mock prompt",
    quick_option: QuickOption | None = None,
    model: str = "foo/bar",
    response_schema: type[BaseModel] | None = MockResponseSchema,
    llm_timeout: float = 60,
    llm_retry: int = 4,
    crawl_timeout: float = 60,
    crawl_retry: int = 4    
) -> UrlExtractionRequest:
    return UrlExtractionRequest(
        source=source,
        prompt=prompt,
        quick_option=quick_option,
        model=model,
        response_schema=response_schema,
        llm_timeout=llm_timeout,
        llm_retry=llm_retry,
        crawl_timeout=crawl_timeout,
        crawl_retry=crawl_retry
    )
    
@pytest.mark.parametrize(
    "source",
    [
        "https://example.com",
        "  https://example.com  "
    ],
    ids=[
        "valid-source-without-trailing-whitespaces",
        "valid-source-with-surrounding-whitespaces"
    ]
)
def test_valid_source(source):
    request = create_valid_url_extraction_model(
        source=source
    )
    assert str(request.source) == "https://example.com/"


@pytest.mark.parametrize(
    "source",
    [
        "",
        "   ",
        None,
    ],
    ids=[
        "empty-string-as-source",
        "whitespaces-as-source",
        "none-as-source",
    ]
)
def test_rejects_blank_source(source):
    with pytest.raises(
        ValidationError,
        match="'source' cannot be empty or whitespace only, please provied a valid url!"
    ) as exc_info:
        create_valid_url_extraction_model(
            source=source  
        )

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0].get("loc") == ("source",)
    assert errors[0].get("type") == "value_error"

@pytest.mark.parametrize(
    "source",
    [
        "example.com",
        "http//example.com",
        "https://",
        "://example.com",
        "://",
        "example",
    ],
    ids = [
            "protocol-missing",
            "no-colon-after-scheme",
            "scheme-with-missing-host",
            "scheme-missing-before-separator",
            "scheme-separator-without-scheme-and-host",
            "single-word-with-no-scheme-or-tld",
        ]
)
def test_rejects_malformed_source(source):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            source=source  
        )

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0].get("loc") == ("source",)
    assert errors[0].get("type") == "url_parsing"


@pytest.mark.parametrize(
    "source",
    [
        123,
        3.14,
        True,
        False,
        ["url", 123],
        ("url", 123),
        {"url", 123},
        {"url": "https://example.com"},
        float("nan"),
        float("inf"),
    ],
    ids=[
        "int-as-source",
        "float-as-source",
        "true-as-source",
        "false-as-source",
        "list-as-source",
        "tuple-as-source",
        "set-as-source",
        "dict-as-source",
        "nan-as-source",
        "inf-as-source",
    ]
)
def test_rejects_non_str_type_source(source):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            source=source
        )

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0].get("loc") == ("source",)
    assert errors[0].get("type") == "url_type"


@pytest.mark.parametrize(
    "model",
    [
        "foo/bar",
        " foo/bar "
    ],
    ids=[
        "valid-model-wihtout-trailing-whitespace",
        "valid-model-with-surrounding-whitespace"
    ]
)
def test_valid_model(model):
    request = create_valid_url_extraction_model(
        model=model
    )

    assert request.model == "foo/bar"

@pytest.mark.parametrize(
    "model",
    [
        "",
        "  ",
        None,
    ],
    ids=[
        "empty-string-as-model",
        "whitespace-as-model",
        "none-as-model",
    ]
)
def test_rejects_blank_model(model):
    with pytest.raises(
        ValidationError,
        match="'model' cannot be empty or whitespace only, please provide a valid model name!"
    ) as exc_info:
        create_valid_url_extraction_model(
            model=model
        )

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0].get("loc") == ("model",)
    assert errors[0].get("type") == "value_error"

@pytest.mark.parametrize(
    "model",
    [
        123,
        3.14,
        True,
        False,
        ["foo/bar", 123],
        ("foo/bar", 123),
        {"model": "foo/bar"},
        float("nan"),
        float("inf")
    ],
    ids=[
        "int-as-model",
        "float-as-model",
        "true-as-model",
        "false-as-model",
        "list-as-model",
        "tuple-as-model",
        "dict-as-model",
        "nan-as-model",
        "inf-as-model"
    ]
)
def test_rejects_non_str_model(model):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            model=model
        )

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0].get("loc") == ("model",)
    assert errors[0].get("type") == "string_type"
