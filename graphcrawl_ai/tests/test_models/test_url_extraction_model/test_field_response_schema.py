import pytest

from pydantic import BaseModel, ValidationError


class MockSchemaNotSubClassOfBaseModel:
    foo: int
    bar: str
    baz: float


@pytest.mark.parametrize(
    "response_schema",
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
        int,
        MockSchemaNotSubClassOfBaseModel,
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
        "int-class-as-value",
        "class-not-inheriting-from-BaseModel-as-value",
    ]
)
def test_rejects_not_a_base_model_type_response_schema(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    response_schema
):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            prompt="mock prompt",
            response_schema=response_schema
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "is_subclass_of",
        (("response_schema",))
    )


def test_rejects_base_model_itself_as_response_schema(
    create_valid_url_extraction_model,
    assert_url_extraction_errors
):
    with pytest.raises(
        ValidationError,
        match="response_schema must be a subclass of BaseModel, not BaseModel itself!"
    ) as exc_info:
        create_valid_url_extraction_model(
            prompt="mock prompt",
            response_schema=BaseModel
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "value_error",
        (("response_schema",))
    )

@pytest.mark.parametrize(
    "quick_option",
    [
        None,
        "summary",
    ],
    ids=[
        "quick-option-passed-none-as-value",
        "valid-quick-option-passed-as-value",
    ]
)
def test_rejects_valid_instruction_with_no_response_schema(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    quick_option
):
    with pytest.raises(
        ValidationError,
        match="'response_schema' cannot be empty, please provide a valid pydantic schema for response model!"
    ) as exc_info:
        create_valid_url_extraction_model(
            prompt="mock prompt",
            quick_option=quick_option,
            response_schema=None
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "value_error",
        (("response_schema",))
    )