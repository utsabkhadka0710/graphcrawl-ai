import pytest

from pydantic import ValidationError


@pytest.mark.parametrize(
    "prompt",
    [
        "mock prompt",
        "  mock prompt  ",
    ],
    ids=[
        "valid-string",
        "valid-string-with-surrounding-whitespace"
    ]
)
def test_accept_valid_prompt_with_valid_response_schema(
    create_valid_url_extraction_model,
    mock_response_schema_class,
    prompt
):
    request = create_valid_url_extraction_model(
        prompt=prompt,
        response_schema=mock_response_schema_class
    )

    assert request.prompt == "mock prompt"
    assert request.response_schema == mock_response_schema_class


def test_custom_prompt_and_response_schema_ignores_quick_option(
    create_valid_url_extraction_model,
    mock_response_schema_class
):
    request = create_valid_url_extraction_model(
        prompt="mock prompt",
        quick_option="summary",
        response_schema=mock_response_schema_class
    )

    assert request.prompt == "mock prompt"
    assert request.response_schema == mock_response_schema_class



def test_rejects_missing_both_prompt_and_quick_option(
    create_valid_url_extraction_model,
    assert_url_extraction_errors
):
    with pytest.raises(
        ValidationError,
        match="Both 'prompt' and 'quick_option' are missing. You must provide at least one of these to instruct the AI."
    ) as exc_info:
        create_valid_url_extraction_model(
            prompt=None,
            quick_option=None
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "value_error",
        (("prompt",))
    )


@pytest.mark.parametrize(
    "prompt, quick_option",
    [
        ("", None),
        (" ", None),
        ("", "summary"),
        (" ", "summary"),
    ],
    ids=[
        "empty-string-as-prompt-with-quick-option-as-none",
        "whitespace-as-prompt-with-quick-option-as-none",
        "empty-string-as-prompt-with-valid-quick-option",
        "whitespace-as-prompt-with-valid-quick-option",
    ]
)
def test_rejects_blank_prompt(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    prompt,
    quick_option
):
    with pytest.raises(
        ValidationError,
        match="'prompt' cannot be empty or whitespace only, please provide a valid prompt!"
    ) as exc_info:
        create_valid_url_extraction_model(
            prompt=prompt,
            quick_option=quick_option,
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "value_error",
        (("prompt",))
    )


@pytest.mark.parametrize(
    "prompt",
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
def test_rejects_malformed_prompt(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    prompt
):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            prompt=prompt
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "string_type",
        (("prompt",))
    )