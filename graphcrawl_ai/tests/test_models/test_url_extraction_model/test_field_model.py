import pytest

from pydantic import ValidationError

@pytest.mark.parametrize(
    "model",
    [
        "foo/bar",
        " foo/bar ",
    ],
    ids=[
        "valid-model-without-trailing-whitespace",
        "valid-model-with-surrounding-whitespace",
    ]
)
def test_valid_model(create_valid_url_extraction_model, model):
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
def test_rejects_blank_model(create_valid_url_extraction_model, model):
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
        float("inf"),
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
        "inf-as-model",
    ]
)
def test_rejects_non_str_model(create_valid_url_extraction_model, model):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            model=model
        )

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0].get("loc") == ("model",)
    assert errors[0].get("type") == "string_type"
