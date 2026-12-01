
# ==========================================
# GROUP MANAGER
# ==========================================

# ------------------------------------------
# CREATE GROUP
# ------------------------------------------

def create_group(client, group_name):

    if not group_name or not group_name.strip():
        raise ValueError("Group name cannot be empty.")

    response = client.rpc(
        "create_group",
        {
            "_name": group_name.strip()
        }
    ).execute()

    return response.data


# ------------------------------------------
# JOIN GROUP USING INVITE CODE
# ------------------------------------------

def join_group(client, invite_code):

    if not invite_code or not invite_code.strip():
        raise ValueError("Please enter an invite code.")

    response = client.rpc(
        "join_group_by_invite_code",
        {
            "_invite_code": invite_code.strip().upper()
        }
    ).execute()

    return response.data


# ------------------------------------------
# GET MY GROUPS
# ------------------------------------------

def get_my_groups(client):

    response = (
        client.table("group_members")
        .select(
            "role, joined_at, groups(id, name, invite_code, created_by, created_at)"
        )
        .execute()
    )

    return response.data or []


# ------------------------------------------
# GET GROUP MEMBERS
# ------------------------------------------

def get_group_members(client, group_id):

    response = (
        client.table("group_members")
        .select("user_id, role, joined_at")
        .eq("group_id", group_id)
        .execute()
    )

    return response.data or []


# ------------------------------------------
# GET GROUP DETAILS
# ------------------------------------------

def get_group_details(client, group_id):

    response = (
        client.table("groups")
        .select("*")
        .eq("id", group_id)
        .maybe_single()
        .execute()
    )

    return response.data


# ------------------------------------------
# CHECK ADMIN ROLE
# ------------------------------------------

def is_group_admin(client, group_id, user_id):

    members = get_group_members(client, group_id)

    for member in members:
        if (
            member["user_id"] == user_id
            and member["role"] == "admin"
        ):
            return True

    return False


# ------------------------------------------
# GET MY ROLE IN A GROUP
# ------------------------------------------

def get_my_group_role(client, group_id, user_id):

    members = get_group_members(client, group_id)

    for member in members:
        if member["user_id"] == user_id:
            return member["role"]

    return None
