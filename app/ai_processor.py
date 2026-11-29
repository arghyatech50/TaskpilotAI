
import re
from datetime import datetime, timedelta


def extract_task_details(user_input):

    now = datetime.now()
    text = user_input.strip()

    # --------------------------------
    # 1. Extract date
    # --------------------------------

    if re.search(r"\btomorrow\b", text, re.IGNORECASE):
        due_date = (now + timedelta(days=1)).strftime("%Y-%m-%d")

    elif re.search(r"\btoday\b", text, re.IGNORECASE):
        due_date = now.strftime("%Y-%m-%d")

    else:
        raise ValueError("Please specify today or tomorrow.")

    # --------------------------------
    # 2. Extract time
    # Supports: 10 AM, 2:30 PM, 14:30
    # --------------------------------

    time_pattern = (
        r"\b(\d{1,2})(?::(\d{2}))?\s*(AM|PM)\b"
        r"|\b([01]?\d|2[0-3]):([0-5]\d)\b"
    )

    match = re.search(time_pattern, text, re.IGNORECASE)

    if not match:
        raise ValueError("Please specify a time, such as 10 AM.")

    if match.group(1):

        hour = int(match.group(1))
        minute = int(match.group(2) or 0)
        period = match.group(3).upper()

        if hour < 1 or hour > 12:
            raise ValueError("Invalid 12-hour time.")

        if period == "PM" and hour != 12:
            hour += 12

        elif period == "AM" and hour == 12:
            hour = 0

    else:

        hour = int(match.group(4))
        minute = int(match.group(5))

    due_time = f"{hour:02d}:{minute:02d}"

    # --------------------------------
    # 3. Extract task title
    # --------------------------------

    title = text

    # Remove starting instruction
    title = re.sub(
        r"(?i)^\s*remind me to\s+",
        "",
        title
    )

    # Remove date words
    title = re.sub(
        r"(?i)\b(today|tomorrow)\b",
        "",
        title
    )

    # Remove extracted time
    title = re.sub(
        time_pattern,
        "",
        title,
        count=1,
        flags=re.IGNORECASE
    )

    # Remove unnecessary connecting words
    title = re.sub(
        r"(?i)\b(at|on)\b",
        "",
        title
    )

    # Clean extra spaces and punctuation
    title = re.sub(r"\s+", " ", title).strip(" .,!?")

    if not title:
        raise ValueError("Please provide a task title.")

    # --------------------------------
    # 4. Return extracted details
    # --------------------------------

    return {
        "title": title,
        "description": title,
        "due_date": due_date,
        "due_time": due_time
    }
