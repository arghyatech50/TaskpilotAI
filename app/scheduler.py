
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta

from app.database import get_connection
from app.notifications import send_notification


def check_tasks():
    connection = get_connection()

    tasks = connection.execute("""
        SELECT * FROM tasks
        WHERE status = 'pending'
          AND due_date IS NOT NULL
          AND due_time IS NOT NULL
    """).fetchall()

    for task in tasks:
        due_datetime = datetime.strptime(
            f"{task['due_date']} {task['due_time']}",
            "%Y-%m-%d %H:%M"
        )

        first_reminder_time = due_datetime - timedelta(minutes=10)

        now = datetime.now()

        last_reminded = task["last_reminded_at"]

        # First reminder: 10 minutes before deadline.
        if last_reminded is None:
            should_remind = now >= first_reminder_time

        else:
            last_reminder_time = datetime.fromisoformat(last_reminded)

            # Repeat every 30 minutes.
            should_remind = (
                now >= last_reminder_time + timedelta(minutes=30)
            )

        if should_remind:
            send_notification(
                "TaskPilot AI Reminder",
                f"Your task is pending: {task['title']}"
            )

            connection.execute("""
                UPDATE tasks
                SET last_reminded_at = ?
                WHERE task_id = ? AND status = 'pending'
            """, (now.isoformat(timespec="seconds"), task["task_id"]))

            connection.commit()

    connection.close()


def start_scheduler():
    scheduler = BackgroundScheduler()

    scheduler.add_job(
        check_tasks,
        trigger="interval",
        minutes=1,
        id="task_reminder_job",
        replace_existing=True
    )

    scheduler.start()

    print("TaskPilot AI scheduler started!")
    print("First reminder: 10 minutes before deadline.")
    print("Repeat interval: 30 minutes.")
