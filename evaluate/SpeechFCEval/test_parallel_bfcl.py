import itertools

from evaluate.SpeechFCEval.utils.compute_metrics_bfcl import ast_checker


def check_parallel(cities, alternatives):
    weather = {
        "name": "weather",
        "parameters": {"properties": {"city": {"type": "string"}}, "required": ["city"]},
    }
    calls = [{"weather": {"city": city}} for city in cities]
    answers = [{"weather": {"city": choices}} for choices in alternatives]
    return ast_checker([weather], calls, answers, "python", "parallel", "fun-audio-chat")


def test_overlapping_alternatives_are_independent_of_call_order():
    answers = [["Paris", "Rome"], ["Rome", "Lima"], ["Paris"]]
    for cities in itertools.permutations(["Paris", "Rome", "Lima"]):
        assert check_parallel(cities, answers)["valid"], cities


def test_one_call_cannot_satisfy_two_answers():
    result = check_parallel(["Paris", "Rome"], [["Paris"], ["Paris"]])
    assert not result["valid"]
    assert result["error_type"] == "parallel_function_checker_no_order:cannot_find_match"
    assert check_parallel(["Paris", "Paris"], [["Paris"], ["Paris"]])["valid"]
