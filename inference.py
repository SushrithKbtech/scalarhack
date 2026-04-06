import os
import re
import sys

import requests
from openai import OpenAI

API_BASE_URL = os.getenv("API_BASE_URL", "https://router.huggingface.co/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "Qwen/Qwen2.5-72B-Instruct")
HF_TOKEN = os.getenv("HF_TOKEN") or os.getenv("API_KEY")
# Optional - if you use from_docker_image():
LOCAL_IMAGE_NAME = os.getenv("LOCAL_IMAGE_NAME")
ENV_BASE_URL = os.getenv("ENV_BASE_URL", "http://localhost:7860")
BENCHMARK = "bugfix-env"
TASKS = ["easy", "medium", "hard"]
MAX_STEPS = 7
SUCCESS_SCORE_THRESHOLD = 0.5

SYSTEM_PROMPT = """You are an expert Python debugger.
You will be given a buggy Python file, a bug report, and a test suite.
Your job is to fix ALL bugs so that all tests pass.
Respond with ONLY the complete fixed Python file inside a ```python code block. Nothing else."""


def log_start(task, env, model):
    print(f"[START] task={task} env={env} model={model}", flush=True)


def log_step(step, action, reward, done, error):
    error_val = error if error else "null"
    done_val = str(done).lower()
    action_short = action.replace("\n", " ")[:80]
    print(
        f"[STEP] step={step} action={action_short} reward={reward:.2f} done={done_val} error={error_val}",
        flush=True,
    )


def log_end(success, steps, score, rewards):
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(
        f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}",
        flush=True,
    )


def extract_code(text: str) -> str:
    match = re.search(r"```python\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def call_env_reset(task_id: str) -> dict:
    response = requests.post(f"{ENV_BASE_URL}/reset", json={"task_id": task_id}, timeout=30)
    response.raise_for_status()
    return response.json()


def call_env_step(patched_code: str, explanation: str = "") -> dict:
    response = requests.post(
        f"{ENV_BASE_URL}/step",
        json={"patched_code": patched_code, "explanation": explanation},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def call_env_close() -> None:
    response = requests.post(f"{ENV_BASE_URL}/close", timeout=10)
    response.raise_for_status()


def get_model_patch(client: OpenAI, obs: dict) -> str:
    user_prompt = f"""Bug Report: {obs['bug_report']}

Buggy Code:
```python
{obs['buggy_code']}
```

Test Suite:
```python
{obs['test_code']}
```

Fix all bugs. Return the complete fixed file."""

    try:
        completion = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=1000,
            stream=False,
        )
        text = (completion.choices[0].message.content or "").strip()
        return extract_code(text)
    except Exception:
        return obs["buggy_code"]


def run_task(client: OpenAI, task_id: str):
    rewards = []
    steps_taken = 0
    score = 0.0
    success = False

    log_start(task=task_id, env=BENCHMARK, model=MODEL_NAME)

    try:
        obs = call_env_reset(task_id)

        for step in range(1, MAX_STEPS + 1):
            patched_code = get_model_patch(client, obs)

            try:
                result = call_env_step(patched_code)
                reward = result.get("reward", 0.0)
                done = result.get("done", False)
                error = result.get("info", {}).get("error", None)
                obs = result.get("observation", obs)
            except Exception as e:
                reward = 0.0
                done = False
                error = str(e)

            rewards.append(reward)
            steps_taken = step
            log_step(step=step, action=patched_code, reward=reward, done=done, error=error)

            if done:
                break

        score = max(rewards) if rewards else 0.0
        score = min(max(score, 0.0), 1.0)
        success = score >= SUCCESS_SCORE_THRESHOLD

    except Exception as e:
        print(f"[DEBUG] Task {task_id} failed: {e}", flush=True)

    finally:
        try:
            call_env_close()
        except Exception:
            pass
        log_end(success=success, steps=steps_taken, score=score, rewards=rewards)

    return score


def main():
    if not HF_TOKEN:
        raise RuntimeError("HF_TOKEN or API_KEY environment variable is required")
    client = OpenAI(base_url=API_BASE_URL, api_key=HF_TOKEN)
    for task_id in TASKS:
        run_task(client, task_id)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(str(exc), file=sys.stderr, flush=True)
        raise
