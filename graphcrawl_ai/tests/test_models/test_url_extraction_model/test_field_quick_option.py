import pytest

from pydantic import ValidationError

from graphcrawl_ai.llm.prompts import summary, products, contacts
from graphcrawl_ai.models.crawl_url.response_models.llm_response import(
    UrlSummaryResponse,
    UrlProductsResponse,
    UrlContactsResponse,

)


@pytest.mark.parametrize(
    "quick_option, resolved_prompt, resolved_response_schema",
    [
        ("summary", summary, UrlSummaryResponse),
        ("products", products, UrlProductsResponse),
        ("contacts", contacts, UrlContactsResponse),
    ],
    ids=[
        "summary-as-quick-option",
        "products-as-quick-option",
        "contacts-as-quick-option",
    ]
)
def test_accept_valid_quick_option_with_no_prompt(
    create_valid_url_extraction_model,
    quick_option,
    resolved_prompt,
    resolved_response_schema
):
    request = create_valid_url_extraction_model(
        prompt=None,
        quick_option=quick_option
    )

    assert request.quick_option == quick_option
    assert request.prompt == resolved_prompt
    assert request.response_schema == resolved_response_schema


def test_valid_quick_option_without_prompt_overrides_custom_response_schema(
        create_valid_url_extraction_model,
        mock_response_schema_class
):
    request = create_valid_url_extraction_model(
        prompt=None,
        quick_option="summary",
        response_schema=mock_response_schema_class
    )

    assert request.quick_option == "summary"
    assert request.prompt == summary
    assert request.response_schema == UrlSummaryResponse


@pytest.mark.parametrize(
    "quick_option",
    [
        "",
        "  ",
        "foo",
        123,
        12.34,
        True,
        False,
        ["summary"],
        {"summary"},
        {"quick_option": "summary"},
        float("nan"),
        float("inf"),
    ],
    ids=[
        "empty-string-as-value",
        "whitespace-as-value",
        "string-word-as-value",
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
def test_rejects_malformed_quick_option_with_valid_prompt(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    quick_option
):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            prompt="mock prompt",
            quick_option=quick_option
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "enum",
        (("quick_option",))
    )


@pytest.mark.parametrize(
    "quick_option",
    [
        "",
        "  ",
        "foo",
        123,
        12.34,
        True,
        False,
        ["summary"],
        {"summary"},
        {"quick_option": "summary"},
        float("nan"),
        float("inf"),
    ],
    ids=[
        "empty-string-as-value",
        "whitespace-as-value",
        "string-word-as-value",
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
def test_rejects_malformed_quick_option_with_no_prompt(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    quick_option
):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            prompt=None,
            quick_option=quick_option
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "enum",
        (("quick_option",))
    )