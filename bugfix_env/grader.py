from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any
from uuid import uuid4

_TMP_ROOT = Path(__file__).resolve().parent.parent / ".bugfix_env_tmp"


def _extract_count(output: str, label: str) -> int:
    match = re.search(rf"(\d+)\s+{label}\b", output)
    return int(match.group(1)) if match else 0


def _extract_first_matching_line(output: str, keywords: tuple[str, ...]) -> str | None:
    for line in output.splitlines():
        if any(keyword in line for keyword in keywords):
            return line.strip()
    return None


def run_tests(patched_code: str, test_code: str) -> dict[str, Any]:
    _TMP_ROOT.mkdir(exist_ok=True)
    reserved_temp_dir = tempfile.mkdtemp(prefix="bugfix_env_", dir=str(_TMP_ROOT.resolve()))
    temp_path = Path(reserved_temp_dir)

    try:
        probe_path = temp_path / ".write_probe"
        probe_path.write_text("ok", encoding="utf-8")
        probe_path.unlink()
    except PermissionError:
        temp_path = _TMP_ROOT / f"manual_{uuid4().hex}"
        temp_path.mkdir(parents=True, exist_ok=True)

    temp_dir = str(temp_path)

    try:
        try:
            compile(patched_code, "solution.py", "exec")
        except SyntaxError as exc:
            location = f"line {exc.lineno}" if exc.lineno is not None else "unknown line"
            return {
                "passed": 0,
                "failed": 0,
                "total": 0,
                "output": "",
                "error": f"SyntaxError: {exc.msg} ({location})",
            }

        solution_path = temp_path / "solution.py"
        test_path = temp_path / "test_solution.py"
        pytest_ini_path = temp_path / "pytest.ini"
        solution_path.write_text(patched_code, encoding="utf-8")
        test_path.write_text(test_code, encoding="utf-8")
        pytest_ini_path.write_text("[pytest]\naddopts = -p no:cacheprovider\n", encoding="utf-8")

        env = os.environ.copy()
        env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

        completed = subprocess.run(
            [sys.executable, "-m", "pytest", "test_solution.py", "-v", "--tb=short"],
            cwd=temp_dir,
            capture_output=True,
            text=True,
            timeout=10,
            env=env,
        )

        stdout = completed.stdout or ""
        stderr = completed.stderr or ""
        output = "\n".join(part for part in (stdout.strip(), stderr.strip()) if part).strip()

        passed = _extract_count(stdout, "passed")
        failed = _extract_count(stdout, "failed")
        errors = _extract_count(stdout, "error") + _extract_count(stdout, "errors")
        collected = _extract_count(stdout, "collected")

        if failed == 0 and errors > 0 and completed.returncode != 0:
            failed = errors

        total = passed + failed
        if total == 0 and collected > 0:
            total = collected

        error = None
        if completed.returncode != 0:
            error = _extract_first_matching_line(
                output,
                ("SyntaxError", "ImportError", "ModuleNotFoundError", "ERROR collecting"),
            )

        return {
            "passed": passed,
            "failed": failed,
            "total": total,
            "output": output,
            "error": error,
        }
    except subprocess.TimeoutExpired:
        return {
            "passed": 0,
            "failed": 0,
            "total": 0,
            "output": "",
            "error": "Timeout: code took too long",
        }
    except Exception as exc:
        return {
            "passed": 0,
            "failed": 0,
            "total": 0,
            "output": "",
            "error": f"{type(exc).__name__}: {exc}",
        }
    finally:
        if os.path.isdir(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
        if reserved_temp_dir != temp_dir and os.path.isdir(reserved_temp_dir):
            shutil.rmtree(reserved_temp_dir, ignore_errors=True)
