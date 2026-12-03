"""Core helpers for LearnMate AI Tutor.

This module contains JSON parsing, quiz validation/scoring, small clearly-labelled
offline reference material, and Gemini -> Groq fallback orchestration.
"""
from __future__ import annotations

import json
import os
import re
from typing import Callable, Any


def _redact_error(error: Exception) -> str:
    message = str(error)
    for env_name in ("GEMINI_API_KEY", "GROQ_API_KEY"):
        secret = os.getenv(env_name, "").strip()
        if secret:
            message = message.replace(secret, "[REDACTED_API_KEY]")
    message = re.sub(r"(?i)(key|token|authorization)\s*[:=]\s*[^\s,;]+", r"\1=[REDACTED]", message)
    return message[:350]


def call_with_fallback(primary: Callable[[], Any], backup: Callable[[], Any],
                       gemini_available: bool = True, groq_available: bool = True):
    """Try Gemini first and then Groq. Returns (answer, provider label)."""
    failures = []
    if gemini_available:
        try:
            return primary(), "Gemini"
        except Exception as exc:
            failures.append(f"Gemini: {type(exc).__name__}: {_redact_error(exc)}")
    if groq_available:
        try:
            return backup(), "Groq (backup)"
        except Exception as exc:
            failures.append(f"Groq: {type(exc).__name__}: {_redact_error(exc)}")
    if not gemini_available and not groq_available:
        raise RuntimeError("No AI provider key is configured. Add GEMINI_API_KEY and/or GROQ_API_KEY to your local .env file.")
    raise RuntimeError("Both configured AI providers failed. " + " | ".join(failures))


def parse_json_response(text: str):
    """Parse JSON even when a model wraps it in markdown or surrounding prose."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("AI returned an empty response instead of JSON.")
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Find the first balanced JSON object/array while respecting quoted strings.
        starts = [i for i, ch in enumerate(cleaned) if ch in "{["]
        for start in starts:
            opening = cleaned[start]
            closing = "}" if opening == "{" else "]"
            depth = 0
            in_string = False
            escaped = False
            for end in range(start, len(cleaned)):
                ch = cleaned[end]
                if in_string:
                    if escaped:
                        escaped = False
                    elif ch == "\\":
                        escaped = True
                    elif ch == '"':
                        in_string = False
                    continue
                if ch == '"':
                    in_string = True
                elif ch == opening:
                    depth += 1
                elif ch == closing:
                    depth -= 1
                    if depth == 0:
                        candidate = cleaned[start:end + 1]
                        try:
                            return json.loads(candidate)
                        except json.JSONDecodeError:
                            break
    raise ValueError("AI did not return valid JSON. Please try generating again.")



def safe_quiz_from_ai(raw: str, expected_count: int = 10):
    parsed = parse_json_response(raw)

    questions = parsed.get("questions", []) if isinstance(parsed, dict) else parsed

    if not isinstance(questions, list):
        raise ValueError("AI quiz format is invalid: expected a questions list.")

    cleaned = []

    for item in questions:
        if not isinstance(item, dict):
            continue

        question = str(item.get("question", item.get("q", ""))).strip()

        options = item.get("options", item.get("choices", []))

        if isinstance(options, dict):
            options = list(options.values())

        if not isinstance(options, list):
            continue

        options = [str(option).strip() for option in options]

        answer = str(
            item.get("answer", item.get("correct_answer", item.get("correct", "")))
        ).strip()

        why = str(
            item.get("why", item.get("explanation", ""))
        ).strip()

        # Support answers such as A, B, C, D
        if answer.upper() in ["A", "B", "C", "D"] and len(options) == 4:
            answer = options[ord(answer.upper()) - ord("A")]

        # Match answer text case-insensitively
        matching_option = next(
            (option for option in options if option.casefold() == answer.casefold()),
            None
        )

        if matching_option:
            answer = matching_option

        if (
            question
            and len(options) == 4
            and all(options)
            and len(set(option.casefold() for option in options)) == 4
            and answer in options
        ):
            cleaned.append({
                "question": question,
                "options": options,
                "answer": answer,
                "why": why or "Review the concept and compare each option."
            })

    # Remove duplicate questions
    unique_questions = []
    seen = set()

    for item in cleaned:
        key = item["question"].casefold()
        if key not in seen:
            seen.add(key)
            unique_questions.append(item)

    cleaned = unique_questions

    if expected_count is not None:
        if len(cleaned) < expected_count:
            raise ValueError(
                f"AI returned only {len(cleaned)} valid questions; "
                f"{expected_count} are required."
            )
        cleaned = cleaned[:expected_count]

    if not cleaned:
        raise ValueError("AI did not return any valid quiz questions.")

    return cleaned

def score_quiz(questions, answers):
    details = []
    score = 0
    for index, question in enumerate(questions):
        selected = answers[index] if index < len(answers) else None
        correct = selected == question.get("answer")
        score += int(correct)
        details.append({"correct": correct, "selected": selected,
                        "answer": question.get("answer"),
                        "why": question.get("why", "")})
    total = len(questions)
    return {"score": score, "total": total,
            "percentage": round(score * 100 / total) if total else 0,
            "details": details}


_OFFLINE_NOTES = {
    ("python", "functions"): """# Python Functions — Offline Reference Notes\n\nA function is a reusable block of code that performs a task. Define it with `def`, give it a name, and call it when needed.\n\n## Example\n```python\ndef greet(name):\n    return f\"Hello, {name}!\"\n\nprint(greet(\"Asha\"))\n```\n\n- **Parameter:** input variable in the function definition (`name`).\n- **Argument:** actual value passed when calling (`\"Asha\"`).\n- **return:** sends a result back to the caller.\n- **Local variable:** created inside a function and normally used there.\n\n## Common mistakes\n- Forgetting the colon after the function header.\n- Incorrect indentation.\n- Printing a value when you need to return it.\n- Defining a function but never calling it.\n\n## Quick practice\n1. Write a function that adds two numbers.\n2. What is the difference between a parameter and an argument?\n3. Why is `return` useful?\n""",
    ("python", "loops"): """# Python Loops — Offline Reference Notes\n\nLoops repeat a block of code. Python commonly uses `for` loops to iterate over a sequence and `while` loops to repeat while a condition remains true.\n\n## Examples\n```python\nfor number in range(1, 4):\n    print(number)\n\ncount = 1\nwhile count <= 3:\n    print(count)\n    count += 1\n```\n\n- `range(1, 4)` produces 1, 2, 3 (the stop value is excluded).\n- `break` exits the loop.\n- `continue` skips to the next iteration.\n- Update the condition variable in a `while` loop to avoid an infinite loop.\n\n## Quick practice\n1. What values does `range(2, 5)` produce?\n2. How does `break` differ from `continue`?\n3. Write a loop that prints the numbers 1 to 5.\n""",
}


def offline_explanation_for(subject, topic, language="English"):
    key = (str(subject).strip().lower(), str(topic).strip().lower())
    return _OFFLINE_NOTES.get(key)


_OFFLINE_QUIZZES = {
    ("python", "functions"): [
        ("Which keyword defines a function in Python?", ["func", "def", "function", "define"], "def", "Python uses `def` to define a function."),
        ("What does `return` do?", ["Repeats code", "Stops Python", "Sends a value back", "Imports a module"], "Sends a value back", "`return` sends a result to the code that called the function."),
        ("Which is a valid function call?", ["greet()", "def greet", "call greet", "greet[]"], "greet()", "Parentheses are used to call a function."),
        ("In `def add(a, b):`, what are a and b?", ["Arguments", "Parameters", "Modules", "Classes"], "Parameters", "Names in the function definition are parameters."),
        ("What is an argument?", ["A value passed to a function", "A function name", "A loop", "A Python keyword"], "A value passed to a function", "Arguments are the actual values supplied in a function call."),
        ("Which statement sends 10 back from a function?", ["print 10", "return 10", "break 10", "yielding 10"], "return 10", "Use `return 10` to return the integer 10."),
        ("What is the main benefit of functions?", ["They remove all errors", "They make code reusable", "They replace variables", "They speed up every program"], "They make code reusable", "Functions package reusable logic."),
        ("What happens if a function has no return statement?", ["It returns None", "It returns 0", "It crashes", "It repeats forever"], "It returns None", "Python functions return `None` by default."),
        ("Which indentation is required for a function body?", ["No indentation", "Consistent indentation", "Only tabs", "Indentation only on return"], "Consistent indentation", "Python uses indentation to mark the function body."),
        ("How do you give parameter x a default value of 5?", ["def f(x:5)", "def f(x=5):", "def f(5=x):", "f default x 5"], "def f(x=5):", "Default values use the equals sign in the parameter list."),
    ],
    ("python", "loops"): [
        ("Which loop iterates over a sequence?", ["for", "switch", "repeat-until", "case"], "for", "A `for` loop iterates over items in a sequence."),
        ("What does `range(1, 4)` produce?", ["1, 2, 3", "1, 2, 3, 4", "0, 1, 2, 3", "2, 3, 4"], "1, 2, 3", "The stop value 4 is excluded."),
        ("Which keyword exits a loop immediately?", ["skip", "break", "continue", "pass"], "break", "`break` exits the nearest loop."),
        ("Which keyword skips to the next iteration?", ["break", "stop", "continue", "next"], "continue", "`continue` moves to the next loop iteration."),
        ("Which loop is condition-controlled?", ["while", "for-each only", "switch", "case"], "while", "A `while` loop continues while its condition is true."),
        ("What can cause an infinite while loop?", ["A condition that never becomes false", "Using print", "Using a variable", "A short list"], "A condition that never becomes false", "Make sure the loop condition can eventually become false."),
        ("How many times does `for x in range(3)` run?", ["2", "3", "4", "0"], "3", "The values are 0, 1, and 2."),
        ("Which statement does nothing as a placeholder?", ["break", "pass", "continue", "return"], "pass", "`pass` is a no-operation placeholder statement."),
        ("What is a nested loop?", ["A loop inside another loop", "A loop with no condition", "A loop that never ends", "A function in a loop"], "A loop inside another loop", "Nested loops place one loop inside another."),
        ("Which is a valid loop header?", ["for n in range(5):", "for n range 5", "loop n 5", "repeat n in 5"], "for n in range(5):", "A Python `for` loop uses `for variable in iterable:`."),
    ],
}


def offline_quiz_for(subject, topic, language="English"):
    rows = _OFFLINE_QUIZZES.get((str(subject).strip().lower(), str(topic).strip().lower()))
    if not rows:
        return None
    return [{"question": q, "options": opts[:], "answer": ans, "why": why}
            for q, opts, ans, why in rows]
