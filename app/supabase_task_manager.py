
from datetime import datetime, date, time


# ==========================================
# CREATE TASK
# ==========================================

def add_task(
    client,
    user_id,
    title,
    description="",
    due_date=None,
    due_time=None,
    priority="medium",
    group_id=None,
    assigned_to=None
):
    if not title or not title.strip():
        raise ValueError("Task title cannot be empty.")

    task_data = {
        "title": title.strip(),
        "description": description or "",
        "due_date": due_date,
        "due_time": due_time,
        "priority": priority.lower(),
        "group_id": group_id,
        "created_by": user_id,
        "assigned_to": assigned_to
    }

    response = (
        client.table("tasks")
        .insert(task_data)
        .execute()
    )

    return response.data[0] if response.data else None


# ==========================================
# FETCH TASKS
# ==========================================

def get_all_tasks(client):
    response = (
        client.table("tasks")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


def get_personal_tasks(client, user_id):
    response = (
        client.table("tasks")
        .select("*")
        .is_("group_id", "null")
        .eq("created_by", user_id)
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


def get_group_tasks(client, group_id):
    response = (
        client.table("tasks")
        .select("*")
        .eq("group_id", group_id)
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


# ==========================================
# COMPLETE TASK
# ==========================================

def complete_task(client, task_id):
    response = (
        client.table("tasks")
        .update({
            "status": "completed"
        })
        .eq("id", task_id)
        .execute()
    )

    return response.data[0] if response.data else None


# ==========================================
# UPDATE TASK
# ==========================================

def update_task(
    client,
    task_id,
    title,
    description,
    due_date,
    due_time,
    priority="medium"
):
    response = (
        client.table("tasks")
        .update({
            "title": title,
            "description": description or "",
            "due_date": due_date,
            "due_time": due_time,
            "priority": priority.lower()
        })
        .eq("id", task_id)
        .execute()
    )

    return response.data[0] if response.data else None


# ==========================================
# DELETE TASK
# ==========================================

def delete_task(client, task_id):
    response = (
        client.table("tasks")
        .delete()
        .eq("id", task_id)
        .execute()
    )

    return response.data[0] if response.data else None


# ==========================================
# FILTER TASKS
# ==========================================

def get_pending_tasks(client):
    response = (
        client.table("tasks")
        .select("*")
        .eq("status", "pending")
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


def get_completed_tasks(client):
    response = (
        client.table("tasks")
        .select("*")
        .eq("status", "completed")
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


# ==========================================
# ASSIGNMENT SUPPORT
# ==========================================

def get_group_members(client, group_id):
    response = (
        client.table("group_members")
        .select("user_id, role, joined_at")
        .eq("group_id", group_id)
        .execute()
    )

    return response.data or []


# ==========================================
# TASK STATUS
# ==========================================

def get_task_status(task):
    if task["status"] == "completed":
        return "Completed"

    due_date = task.get("due_date")
    due_time = task.get("due_time")

    if not due_date or not due_time:
        return "Pending"

    if isinstance(due_date, date):
        date_value = due_date.strftime("%Y-%m-%d")
    else:
        date_value = str(due_date)

    if isinstance(due_time, time):
        time_value = due_time.strftime("%H:%M")
    else:
        time_value = str(due_time)[:5]

    due_datetime = datetime.strptime(
        f"{date_value} {time_value}",
        "%Y-%m-%d %H:%M"
    )

    if datetime.now() > due_datetime:
        return "Overdue"

    return "Pending"


# ==========================================
# ASSIGN GROUP TASK
# ==========================================

def assign_task(client, task_id, assigned_to):

    response = client.rpc(
        "assign_group_task",
        {
            "_task_id": task_id,
            "_assigned_to": assigned_to
        }
    ).execute()

    return response.data
