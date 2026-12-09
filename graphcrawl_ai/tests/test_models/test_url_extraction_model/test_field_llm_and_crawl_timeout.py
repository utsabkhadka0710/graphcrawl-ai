import pytest

from pydantic import ValidationError

@pytest.mark.parametrize(
    "timeout",
    [
        10,
        10.10,
        "10",
        " 10 ",
        "10.10",
        " 10.10 ",
        0.0001,
    ],
    ids=[
        "int-as-value",
        "float-as-value",
        "int-num-string",
        "int-num-string-with-surrounding-whitespace",
        "float-num-string",
        "float-num-string-with-surrounding-whitespace",
        "float-close-to-gt-zero-boundary-0.0001-as-value",
    ]
)
def test_valid_llm_and_crawl_timeout_value(create_valid_url_extraction_model, timeout):
    request = create_valid_url_extraction_model(
        llm_timeout=timeout,
        crawl_timeout=timeout,
    )

    assert request.llm_timeout == float(timeout)
    assert request.crawl_timeout == float(timeout)

@pytest.mark.parametrize(
    "timeout",
    [
        None,
        [10],
        {10},
        {"timeout": 10},
    ],
    ids=[
        "none-as-value",
        "list-as-value",
        "set-as-value",
        "dict-as-value",
    ]
)
def test_rejects_malformed_llm_and_crawl_timeout_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    timeout
    ):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_timeout=timeout,
            crawl_timeout=timeout,
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "float_type",
        ("llm_timeout", "crawl_timeout")
    )


@pytest.mark.parametrize(
    "timeout",
    [
        "",
        "  ",
        "ten",
        "10s",
    ],
    ids=[
        "empty-string-as-value",
        "whitespace-as-value",
        "word-as-value",
        "num-str-with-letter",
    ]
)
def test_reject_not_a_num_string_as_llm_and_crawl_retry_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    timeout):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_timeout=timeout,
            crawl_timeout=timeout
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "float_parsing",
        ("llm_timeout", "crawl_timeout")
    )


@pytest.mark.parametrize(
    "timeout",
    [
        True,
        False,
    ],
    ids=[
        "true-as-timeout",
        "false-as-timeout",
    ]
)
def test_rejects_bool_llm_and_crawl_timeout_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    timeout
    ):
    with pytest.raises(
        ValidationError,
        match=f"expected a valid float but received '{timeout}', try again with a valid data type!"
    ) as exc_info:
        create_valid_url_extraction_model(
            llm_timeout=timeout,
            crawl_timeout=timeout,
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "value_error",
        ("llm_timeout", "crawl_timeout")
    )


@pytest.mark.parametrize(
    "timeout",
    [
        "nan",
        "inf",
        float("nan"),
        float("inf"),
    ],
    ids=[
        "str-nan-as-value",
        "str-inf-as-value",
        "float-nan-as-value",
        "float-inf-as-value",
    ]
)
def test_rejects_non_finite_numbers_as_llm_and_crawl_timeout_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    timeout
    ):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_timeout=timeout,
            crawl_timeout=timeout,
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "finite_number",
        ("llm_timeout", "crawl_timeout")
    )


@pytest.mark.parametrize(
    "timeout",
    [
        0,
        -0.99,
        -10,
        -10.10,
        "-10",
        "-10.10"

    ],
    ids=[
        "zero-as-value",
        "negative-float-close-to-gt-zero-as-value",
        "negative-int-as-value",
        "negative-float-as-value",
        "negative-int-num-string",
        "negative-float-num-string",
    ]
)
def test_rejects_not_greater_than_zero_llm_and_crawl_timeout_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    timeout
    ):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_timeout=timeout,
            crawl_timeout=timeout,
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "greater_than",
        ("llm_timeout", "crawl_timeout")
    )
    