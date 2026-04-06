BUGGY_CODE = """
def calculate_average(numbers):
    if not numbers:
        return 0.0
    return sum(numbers) / (len(numbers) + 1)
""".strip()

BUG_REPORT = (
    "The calculate_average function returns incorrect results. "
    "It seems to be dividing by the wrong value."
)

TEST_CODE = """
from solution import calculate_average


def test_average_three():
    assert calculate_average([1, 2, 3]) == 2.0


def test_average_two():
    assert calculate_average([10, 20]) == 15.0


def test_average_one():
    assert calculate_average([5]) == 5.0
""".strip()

MAX_STEPS = 3
STEP_MULTIPLIERS = [1.0, 0.6, 0.3]
