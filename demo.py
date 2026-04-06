import requests

ENV_BASE_URL = "http://127.0.0.1:7860"

PATCHES = {
    "easy": """def calculate_average(numbers):
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)
""",
    "medium": """class BankAccount:
    def __init__(self, balance=0):
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount
        return self.balance

    def withdraw(self, amount):
        if self.balance < amount:
            return False
        self.balance -= amount
        return True

    def get_balance(self):
        return self.balance
""",
    "hard": """class TaskScheduler:
    def __init__(self):
        self.tasks = []

    def add_task(self, name, priority):
        self.tasks.append((priority, name))

    def get_next_task(self):
        if not self.tasks:
            return None
        best_index, (_, best_name) = max(
            enumerate(self.tasks),
            key=lambda item: item[1][0],
        )
        self.tasks.pop(best_index)
        return best_name

    def cancel_task(self, name):
        for index, (_, task_name) in enumerate(self.tasks):
            if task_name == name:
                self.tasks.pop(index)
                return True
        return False

    def get_all_pending(self):
        return sorted(self.tasks, key=lambda item: item[0], reverse=True)
""",
}


def run_demo() -> None:
    for task_id, patch in PATCHES.items():
        reset_response = requests.post(
            f"{ENV_BASE_URL}/reset",
            json={"task_id": task_id},
            timeout=10,
        )
        reset_response.raise_for_status()

        step_response = requests.post(
            f"{ENV_BASE_URL}/step",
            json={"patched_code": patch, "explanation": "Demo patch"},
            timeout=20,
        )
        step_response.raise_for_status()
        result = step_response.json()

        print(
            f"{task_id}: reward={result['reward']:.2f} done={result['done']} "
            f"passed={result['info']['tests_passed']}/{result['info']['tests_total']}"
        )

        requests.post(f"{ENV_BASE_URL}/close", timeout=10).raise_for_status()


if __name__ == "__main__":
    run_demo()
