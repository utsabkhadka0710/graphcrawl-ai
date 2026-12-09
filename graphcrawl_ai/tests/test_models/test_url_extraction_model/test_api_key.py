import pytest

from pydantic import ValidationError
from graphcrawl_ai.models.crawl_url.request_models.user_request import UrlExtractionRequest


@pytest.mark.parametrize(
    "api_key",
    [
        "abc-def-ghi",
        " abc-def-ghi ",
    ],
    ids=[
        "valid-string-as-value",
        "string-with-surrounding-whitespace-as-value"
    ]
)
def test_accept_valid_api_key(
    create_valid_url_extraction_model,
    api_key
):
    request = create_valid_url_extraction_model(
        api_key=api_key
    )

    assert request.api_key == "abc-def-ghi"


@pytest.mark.parametrize(
    "api_key",
    [
        123,
        12.34,
        True,
        False,
        ["mock prompt"],
        {"mock prompt"},
        {"prompt": "mock_prompt"},
        float("nan"),
        float("inf"),
    ],
    ids=[
        "int-as-value",
        "float-as-value",
        "true-as-value",
        "false-as-value",
        "list-as-value",
        "set-as-value",
        "dict-as-value",
        "nan-as-value",
        "inf-as-value",
    ]
)
def test_rejects_malformed_api_key(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    api_key
):
    with pytest.raises(ValidationError) as exc_info: 
        create_valid_url_extraction_model(
            api_key=api_key
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "string_type",
        (("api_key",))
    )


@pytest.mark.parametrize(
    "api_key",
    [
        "",
        " "
    ]
)
def test_rejects_empty_string_for_api_key(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    api_key
):
    with pytest.raises(
        ValidationError,
        match="'api_key' passed through parameter and got empty key, please try again with 'env' or pass in the valid non-empty key!"
    ) as exc_info:
        create_valid_url_extraction_model(
            api_key=api_key
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "value_error",
        (("api_key",))
    )