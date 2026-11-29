
from datetime import datetime

def get_task_status(task):

    # Completed tasks should remain completed

    if task["status"] == "completed":
        return "Completed"

    due_date = task["due_date"]
    due_time = task["due_time"]

    # Combine date and time

    due_datetime = datetime.strptime(
        f"{due_date} {due_time}",
        "%Y-%m-%d %H:%M"
    )

    current_datetime = datetime.now()

    # Check whether deadline has passed

    if current_datetime > due_datetime:
        return "Overdue"

    return "Pending"
