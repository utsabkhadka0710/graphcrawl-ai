import pytest

from pydantic import ValidationError

@pytest.mark.parametrize(
    "retry",
    [
        10,
        10.00,
        "10",
        " 10 ",
        "10.00",
        " 10.00 ",
    ],
    ids=[
        "int-as-value",
        "float-with-no-fractional-part",
        "int-num-string",
        "int-num-string-with-surrounding-whitespace",
        "float-num-string-with-no-fractional-part",
        "float-num-string-with-surrounding-whitespace-with-no-fractional-part",
    ]
)
def test_valid_llm_and_crawl_retry_value(create_valid_url_extraction_model, retry):
    request = create_valid_url_extraction_model(
        llm_retry=retry,
        crawl_retry=retry,
    )

    assert request.llm_retry == 10
    assert request.crawl_retry == 10

@pytest.mark.parametrize(
    "retry",
    [
        0,
        0.00,
        "0",
        " 0 ",
        "0.00",
        " 0.00 ",
    ],
    ids=[
        "int-zero-as-value",
        "float-zero-as-value",
        "int-zero-num-string",
        "int-zero-num-string-with-surrounding-whitespace",
        "float-zero-num-string-with-surrounding-whitespace",
        "float-zero-num-string",
    ]
)
def test_accept_zero_llm_and_crawl_retry_value(create_valid_url_extraction_model, retry):
    request = create_valid_url_extraction_model(
        llm_retry=retry,
        crawl_retry=retry,
    )

    assert request.llm_retry == 0
    assert request.crawl_retry == 0

@pytest.mark.parametrize(
    "retry",
    [
        None,
        [10],
        {10},
        {"retry": 10},
    ],
    ids=[
        "none-as-value",
        "list-as-value",
        "set-as-value",
        "dict-as-value",
    ]
)
def test_rejects_malformed_llm_and_crawl_retry_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    retry
    ):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_retry=retry,
            crawl_retry=retry,
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "int_type",
        ("llm_retry", "crawl_retry")
    )


@pytest.mark.parametrize(
    "retry",
    [
        10.10,
        -10.10,
    ],
    ids=[
        "positive-float-value",
        "negative-float-value"
    ]
)
def test_rejects_float_with_fraction_part_llm_and_crawl_retry_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    retry
    ):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_retry=retry,
            crawl_retry=retry,
        )
    
    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "int_from_float",
        ("llm_retry", "crawl_retry")
    )


@pytest.mark.parametrize(
    "retry",
    [
        "10.10",
        " 10.10 ",
    ],
    ids=[
        "float-num-string-with-fractional-part", 
        "float-num-string-with-fractional-part-with-surrounding-whitespace", 
    ]
)
def test_rejects_float_num_string_with_fraction_part_llm_and_crawl_retry_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    retry
    ):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_retry=retry,
            crawl_retry=retry
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "int_parsing",
        ("llm_retry", "crawl_retry")
    )


@pytest.mark.parametrize(
    "retry",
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
    retry):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_retry=retry,
            crawl_retry=retry
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "int_parsing",
        ("llm_retry", "crawl_retry")
    )

@pytest.mark.parametrize(
    "retry",
    [
        True,
        False,
    ],
    ids=[
        "true-as-retry",
        "false-as-retry",
    ]
)
def test_rejects_bool_llm_and_crawl_retry_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    retry
    ):
    with pytest.raises(
        ValidationError,
        match=f"expected a valid int but received '{retry}', try again with a valid data type!"
    ) as exc_info:
        create_valid_url_extraction_model(
            llm_retry=retry,
            crawl_retry=retry,
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "value_error",
        ("llm_retry", "crawl_retry")
    )


@pytest.mark.parametrize(
    "retry",
    [
        float("nan"),
        float("inf"),
    ],
    ids=[
        "nan-as-value",
        "inf-as-value",
    ]
)
def test_rejects_non_finite_numbers_as_llm_and_crawl_retry_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    retry
    ):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_retry=retry,
            crawl_retry=retry,
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "finite_number",
        ("llm_retry", "crawl_retry")
    )


@pytest.mark.parametrize(
    "retry",
    [
        -1,
        -10,
        "-10",
        " -10 ",
    ],
    ids=[
        "negative-int-close-to-less-than-zero-boundary-(-1)-as-value",
        "negative-int-as-value",
        "negative-int-num-string-as-value",
        "negative-int-num-string-with-surrounding-whitespace-as-value"
    ]
)
def test_rejects_less_than_zero_llm_and_crawl_retry_value(
    create_valid_url_extraction_model,
    assert_url_extraction_errors,
    retry
    ):
    with pytest.raises(ValidationError) as exc_info:
        create_valid_url_extraction_model(
            llm_retry=retry,
            crawl_retry=retry,
        )

    errors = exc_info.value.errors()
    assert_url_extraction_errors(
        errors,
        "greater_than_equal",
        ("llm_retry", "crawl_retry")
    )

