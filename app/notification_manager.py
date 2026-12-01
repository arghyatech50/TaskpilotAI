
# ==========================================
# NOTIFICATION MANAGER
# ==========================================

# ------------------------------------------
# GET MY NOTIFICATIONS
# ------------------------------------------

def get_my_notifications(client, limit=50):

    response = (
        client.table("notifications")
        .select("*")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )

    return response.data or []


# ------------------------------------------
# GET UNREAD NOTIFICATIONS
# ------------------------------------------

def get_unread_notifications(client):

    response = (
        client.table("notifications")
        .select("*")
        .eq("is_read", False)
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


# ------------------------------------------
# GET UNREAD COUNT
# ------------------------------------------

def get_unread_count(client):

    response = (
        client.table("notifications")
        .select("id")
        .eq("is_read", False)
        .execute()
    )

    return len(response.data or [])


# ------------------------------------------
# MARK ONE AS READ
# ------------------------------------------

def mark_notification_as_read(client, notification_id):

    response = (
        client.table("notifications")
        .update({
            "is_read": True
        })
        .eq("id", notification_id)
        .execute()
    )

    return response.data[0] if response.data else None


# ------------------------------------------
# MARK ALL AS READ
# ------------------------------------------

def mark_all_as_read(client):

    response = (
        client.table("notifications")
        .update({
            "is_read": True
        })
        .eq("is_read", False)
        .execute()
    )

    return response.data or []


# ------------------------------------------
# GET LATEST NOTIFICATIONS
# ------------------------------------------

def get_latest_notifications(client, limit=5):

    response = (
        client.table("notifications")
        .select("*")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )

    return response.data or []
