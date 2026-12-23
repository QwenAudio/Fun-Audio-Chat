import itertools

from evaluate.SpeechFCEval.utils.compute_metrics_acebench import normal_checker


def schema(name):
    return {
        "name": name,
        "parameters": {"properties": {"city": {"type": "string"}}, "required": ["city"]},
    }


def check(cities, expected, names=("weather",)):
    calls = [{"weather": {"city": city}} for city in cities]
    answers = {"weather_" + str(i): {"city": city} for i, city in enumerate(expected)}
    return normal_checker([schema(name) for name in names], calls, answers, "weather", "multiple")


def test_each_expected_call_needs_its_own_prediction():
    assert not check(["Rome", "Paris"], ["Rome", "Rome"])["valid"]
    assert check(["Rome", "Rome"], ["Rome", "Rome"])["valid"]


def test_overlapping_city_matches_can_be_reassigned():
    for cities in itertools.permutations(["New York", "York"]):
        for expected in itertools.permutations(["York", "New York"]):
            assert check(cities, expected)["valid"]


def test_normalized_function_names_use_the_exact_description():
    for names in itertools.permutations(["we", "weather"]):
        assert check(["Paris", "Rome"], ["Rome", "Paris"], names)["valid"]
        result = normal_checker(
            [schema(name) for name in names],
            [{"weather": {"city": "Rome"}}],
            {"weather": {"city": "Rome"}},
            "weather",
            "multiple",
        )
        assert result["valid"]
