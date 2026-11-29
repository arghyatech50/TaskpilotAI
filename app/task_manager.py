
from app.database import get_connection


# --------------------------------
# Add New Task
# --------------------------------

def add_task(
    title,
    description="",
    due_date=None,
    due_time=None,
    priority="Medium"
):

    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO tasks (
            title,
            description,
            due_date,
            due_time,
            priority
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        title,
        description,
        due_date,
        due_time,
        priority
    ))

    task_id = cursor.lastrowid

    connection.commit()
    connection.close()

    print(f"Task added successfully! Task ID: {task_id}")


# --------------------------------
# View All Tasks
# --------------------------------

def view_tasks():

    connection = get_connection()

    tasks = connection.execute(
        "SELECT * FROM tasks ORDER BY task_id"
    ).fetchall()

    connection.close()

    if not tasks:

        print("No tasks found.")
        return

    for task in tasks:

        print("-" * 40)

        print(f"ID: {task['task_id']}")
        print(f"Title: {task['title']}")
        print(f"Description: {task['description']}")
        print(f"Due Date: {task['due_date']}")
        print(f"Due Time: {task['due_time']}")
        print(f"Priority: {task['priority']}")
        print(f"Status: {task['status']}")


# --------------------------------
# Complete Task
# --------------------------------

def complete_task(task_id):

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE tasks
        SET status = 'completed'
        WHERE task_id = ?
    """, (task_id,))

    connection.commit()
    connection.close()

    if cursor.rowcount > 0:

        print(f"Task {task_id} marked as completed!")

    else:

        print(f"Task {task_id} not found.")


# --------------------------------
# Delete Task
# --------------------------------

def delete_task(task_id):

    connection = get_connection()

    cursor = connection.execute(
        "DELETE FROM tasks WHERE task_id = ?",
        (task_id,)
    )

    connection.commit()
    connection.close()

    if cursor.rowcount > 0:

        print(f"Task {task_id} deleted successfully!")

    else:

        print(f"Task {task_id} not found.")


# --------------------------------
# Update Existing Task
# --------------------------------

def update_task(
    task_id,
    title,
    description,
    due_date,
    due_time,
    priority="Medium"
):

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE tasks
        SET title = ?,
            description = ?,
            due_date = ?,
            due_time = ?,
            priority = ?,
            last_reminded_at = NULL
        WHERE task_id = ?
    """, (
        title,
        description,
        due_date,
        due_time,
        priority,
        task_id
    ))

    connection.commit()
    connection.close()

    if cursor.rowcount > 0:

        print(f"Task {task_id} updated successfully!")

    else:

        print(f"Task {task_id} not found.")
