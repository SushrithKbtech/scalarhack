---
title: bugfix-env
emoji: 🐛
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
tags:
  - openenv
  - code
  - debugging
  - software-engineering
---

# bugfix-env

## Description
An OpenEnv environment where AI agents must localize and fix bugs in Python code.
Given a buggy Python file, a natural language bug report, and a test suite, the agent
must produce a patched file that passes all tests.

## Motivation
Bug fixing is one of the most common real-world software engineering tasks.
This environment enables training and evaluation of AI agents on realistic debugging scenarios.

## Observation Space
- `buggy_code`: Full buggy Python source file as string
- `bug_report`: Natural language description of the bug(s)
- `test_code`: Pytest test suite that validates correctness
- `task_id`: `"easy"`, `"medium"`, or `"hard"`
- `step_number`: Current step
- `previous_attempts`: List of prior patched code attempts

## Action Space
- `patched_code`: Complete fixed Python source file
- `explanation`: Optional natural language explanation of changes

## Tasks
- `easy`: Fix a single off-by-one arithmetic bug in `calculate_average` (3 tests, max 3 steps)
- `medium`: Fix two bugs in a `BankAccount` class (5 tests, max 5 steps)
- `hard`: Fix three bugs in a `TaskScheduler` class (8 tests, max 7 steps)

## Reward Design
Each attempt is graded by running `pytest` against the submitted patch. Reward is:

- `easy`: `(tests_passed / tests_total) * [1.0, 0.6, 0.3][step - 1]`
- `medium`: `(tests_passed / tests_total) * [1.0, 0.85, 0.7, 0.6, 0.5][step - 1]`
- `hard`: `(tests_passed / tests_total) * [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4][step - 1]`

This provides dense partial credit while penalizing late fixes and invalid submissions such as syntax errors or timeouts.

## Setup
```bash
docker build -t bugfix-env .
docker run -p 7860:7860 bugfix-env
```

## Local Development
```bash
uv lock
uv run server
openenv validate
```

## Running Inference
```bash
export HF_TOKEN=your_token
export API_BASE_URL=https://router.huggingface.co/v1
export MODEL_NAME=Qwen/Qwen2.5-72B-Instruct
export ENV_BASE_URL=http://localhost:7860
python inference.py
```

## Demo
```bash
python demo.py
```

## HTTP Endpoints
- `POST /reset` with `{"task_id": "easy" | "medium" | "hard"}`
- `POST /step` with `{"patched_code": "...", "explanation": "..."}`
- `GET /state`
- `GET /health`
- `GET /metadata`
- `GET /schema`

## Baseline Scores
- `easy`: 0.90
- `medium`: 0.70
- `hard`: 0.40
