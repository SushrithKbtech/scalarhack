BUGGY_CODE = """
class TaskScheduler:
    def __init__(self):
        self.tasks = []

    def add_task(self, name, priority):
        self.tasks.append((priority, name))

    def get_next_task(self):
        if not self.tasks:
            return None
        priority, name = self.tasks.pop(0)
        return name

    def cancel_task(self, name):
        for index, (_, task_name) in enumerate(self.tasks):
            if task_name == name:
                self.tasks.pop(index)
                return True
        raise KeyError(f"Task not found: {name}")

    def get_all_pending(self):
        return list(self.tasks)
""".strip()

BUG_REPORT = (
    "The TaskScheduler has three bugs: it retrieves the wrong priority task, "
    "crashes when cancelling non-existent tasks, and returns pending tasks "
    "in the wrong order."
)

TEST_CODE = """
from solution import TaskScheduler


def build_scheduler():
    scheduler = TaskScheduler()
    scheduler.add_task("lint", 1)
    scheduler.add_task("test", 3)
    scheduler.add_task("deploy", 5)
    return scheduler


def test_get_next_task_returns_highest_priority():
    scheduler = build_scheduler()
    assert scheduler.get_next_task() == "deploy"


def test_get_next_task_removes_only_the_highest_priority_task():
    scheduler = build_scheduler()
    assert scheduler.get_next_task() == "deploy"
    assert scheduler.get_next_task() == "test"


def test_get_next_task_on_empty_scheduler_returns_none():
    scheduler = TaskScheduler()
    assert scheduler.get_next_task() is None


def test_cancel_existing_task_returns_true_and_removes_it():
    scheduler = build_scheduler()
    assert scheduler.cancel_task("test") is True
    assert scheduler.get_all_pending() == [(5, "deploy"), (1, "lint")]


def test_cancel_missing_task_returns_false():
    scheduler = build_scheduler()
    assert scheduler.cancel_task("non-existent") is False


def test_get_all_pending_returns_tasks_sorted_by_priority_descending():
    scheduler = build_scheduler()
    assert scheduler.get_all_pending() == [(5, "deploy"), (3, "test"), (1, "lint")]


def test_mixed_operations_maintain_correct_priority_order():
    scheduler = TaskScheduler()
    scheduler.add_task("documentation", 1)
    scheduler.add_task("release", 5)
    scheduler.add_task("integration", 3)
    scheduler.cancel_task("release")
    scheduler.add_task("security", 4)
    assert scheduler.get_next_task() == "security"
    assert scheduler.get_next_task() == "integration"
    assert scheduler.get_next_task() == "documentation"


def test_pending_tasks_remain_sorted_after_popping_highest_priority():
    scheduler = build_scheduler()
    scheduler.get_next_task()
    assert scheduler.get_all_pending() == [(3, "test"), (1, "lint")]
""".strip()

MAX_STEPS = 7
STEP_MULTIPLIERS = [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4]
