import pytest

from pydantic import ValidationError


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
def test_valid_source(create_valid_url_extraction_model, source):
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
def test_rejects_blank_source(create_valid_url_extraction_model, source):
    with pytest.raises(
        ValidationError,
        match="'source' cannot be empty or whitespace only, please provide a valid url!"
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
def test_rejects_malformed_source(create_valid_url_extraction_model, source):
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
def test_rejects_non_str_type_source(create_valid_url_extraction_model, source):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            source=source
        )

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0].get("loc") == ("source",)
    assert errors[0].get("type") == "url_type"
