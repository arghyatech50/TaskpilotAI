
# ==========================================
# PROFILE MANAGER
# ==========================================

# ------------------------------------------
# GET MY PROFILE
# ------------------------------------------

def get_my_profile(client, user_id):

    response = (
        client.table("profiles")
        .select("id, full_name, email, created_at")
        .eq("id", user_id)
        .maybe_single()
        .execute()
    )

    return response.data


# ------------------------------------------
# GET GROUP MEMBERS WITH PROFILE DETAILS
# ------------------------------------------

def get_group_members_with_profiles(client, group_id):

    # First, retrieve group membership information.
    membership_response = (
        client.table("group_members")
        .select("user_id, role, joined_at")
        .eq("group_id", group_id)
        .execute()
    )

    memberships = membership_response.data or []

    if not memberships:
        return []

    # Retrieve only the profile fields needed for display.
    user_ids = [member["user_id"] for member in memberships]

    profile_response = (
        client.table("profiles")
        .select("id, full_name")
        .in_("id", user_ids)
        .execute()
    )

    profiles = {
        profile["id"]: profile
        for profile in (profile_response.data or [])
    }

    # Combine membership and profile information.
    members = []

    for member in memberships:

        profile = profiles.get(member["user_id"], {})

        members.append({
            "user_id": member["user_id"],
            "full_name": profile.get("full_name") or "Unknown Member",
            "role": member["role"],
            "joined_at": member["joined_at"]
        })

    return members


# ------------------------------------------
# UPDATE MY PROFILE
# ------------------------------------------

def update_my_profile(client, user_id, full_name):

    if not full_name or not full_name.strip():
        raise ValueError("Name cannot be empty.")

    response = (
        client.table("profiles")
        .update({
            "full_name": full_name.strip()
        })
        .eq("id", user_id)
        .execute()
    )

    return response.data[0] if response.data else None
