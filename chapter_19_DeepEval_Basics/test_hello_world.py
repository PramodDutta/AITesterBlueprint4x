from deepeval import assert_test
from deepeval.metrics import ExactMatchMetric
from deepeval.test_case import LLMTestCase


def greet(name: str) -> str:
    return f"Hello, {name}!"


def test_hello_world():
    name = "World"
    test_case = LLMTestCase(
        input=name,
        actual_output=greet(name),
        expected_output="Hello, World!",
    )
    assert_test(test_case, [ExactMatchMetric()])
