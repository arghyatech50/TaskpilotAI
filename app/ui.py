
import sys
from pathlib import Path
from datetime import date, time, datetime

# ================================================
# PROJECT PATH CONFIGURATION
# ================================================

BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


# ================================================
# IMPORTS
# ================================================

import streamlit as st
import streamlit.components.v1 as components

from app.ai_processor import extract_task_details

from app.auth_ui import render_auth_ui, handle_logout

from app.supabase_task_manager import (
    add_task,
    get_personal_tasks,
    get_group_tasks,
    complete_task,
    update_task,
    delete_task,
    get_task_status,
    assign_task
)

from app.group_manager import (
    create_group,
    join_group,
    get_my_groups
)

from app.profile_manager import (
    get_my_profile,
    get_group_members_with_profiles,
    update_my_profile
)

from app.notification_manager import (
    get_my_notifications,
    get_unread_count,
    mark_notification_as_read,
    mark_all_as_read
)


# ================================================
# PAGE CONFIGURATION
# ================================================

st.set_page_config(
    page_title="TaskPilot AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ================================================
# SMOKE ANIMATION
# ================================================

def add_smoke_animation():

    smoke_html = """
    <html>
    <body>
    <script>
    (() => {
        try {
            const parent = window.parent;
            const doc = parent.document;
            const win = parent;

            if (parent.__taskpilotSmokeCleanup) {
                parent.__taskpilotSmokeCleanup();
            }

            const oldCanvas = doc.getElementById(
                "taskpilot-smoke-canvas"
            );

            if (oldCanvas) oldCanvas.remove();

            const canvas = doc.createElement("canvas");
            canvas.id = "taskpilot-smoke-canvas";

            Object.assign(canvas.style, {
                position: "fixed",
                top: "0",
                left: "0",
                width: "100%",
                height: "100%",
                zIndex: "999999",
                pointerEvents: "none",
                opacity: "0.75",
                mixBlendMode: "screen"
            });

            doc.body.appendChild(canvas);

            const ctx = canvas.getContext("2d");

            let width = 0;
            let height = 0;
            let particles = [];

            let mouseX = -100;
            let mouseY = -100;
            let previousX = -100;
            let previousY = -100;

            let animationFrame;

            const colors = [
                [34, 211, 238],
                [59, 130, 246],
                [99, 102, 241],
                [168, 85, 247]
            ];

            function resizeCanvas() {
                const ratio = Math.min(
                    win.devicePixelRatio || 1,
                    2
                );

                width = win.innerWidth;
                height = win.innerHeight;

                canvas.width = width * ratio;
                canvas.height = height * ratio;

                ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
            }

            resizeCanvas();

            function createParticle(x, y, burst = false) {

                if (particles.length > 350) {
                    particles.splice(0, 20);
                }

                const color = colors[
                    Math.floor(Math.random() * colors.length)
                ];

                const angle = Math.random() * Math.PI * 2;

                const speed = burst
                    ? Math.random() * 3 + 0.5
                    : Math.random() * 1.2 + 0.2;

                particles.push({
                    x,
                    y,
                    vx: Math.cos(angle) * speed,
                    vy: Math.sin(angle) * speed - 0.4,
                    size: burst
                        ? Math.random() * 55 + 25
                        : Math.random() * 38 + 18,
                    life: 1,
                    decay: burst
                        ? Math.random() * 0.009 + 0.006
                        : Math.random() * 0.012 + 0.009,
                    color
                });
            }

            function handleMouseMove(event) {

                mouseX = event.clientX;
                mouseY = event.clientY;

                if (previousX < 0 || previousY < 0) {
                    previousX = mouseX;
                    previousY = mouseY;
                    return;
                }

                const distance = Math.hypot(
                    mouseX - previousX,
                    mouseY - previousY
                );

                const count = Math.min(
                    Math.max(Math.floor(distance / 12), 1),
                    5
                );

                for (let i = 0; i < count; i++) {
                    const progress = (i + 1) / count;

                    createParticle(
                        previousX + (mouseX - previousX) * progress,
                        previousY + (mouseY - previousY) * progress
                    );
                }

                previousX = mouseX;
                previousY = mouseY;
            }

            function handleClick(event) {
                for (let i = 0; i < 28; i++) {
                    createParticle(
                        event.clientX,
                        event.clientY,
                        true
                    );
                }
            }

            function handleScroll() {
                if (mouseX >= 0 && mouseY >= 0) {
                    for (let i = 0; i < 5; i++) {
                        createParticle(
                            mouseX + (Math.random() - 0.5) * 35,
                            mouseY + (Math.random() - 0.5) * 35
                        );
                    }
                }
            }

            function animate() {

                ctx.clearRect(0, 0, width, height);

                for (let i = particles.length - 1; i >= 0; i--) {

                    const p = particles[i];

                    p.x += p.vx;
                    p.y += p.vy;

                    p.vx *= 0.985;
                    p.vy *= 0.985;

                    p.size += 0.18;
                    p.life -= p.decay;

                    if (p.life <= 0) {
                        particles.splice(i, 1);
                        continue;
                    }

                    const [r, g, b] = p.color;

                    const gradient = ctx.createRadialGradient(
                        p.x, p.y, 0,
                        p.x, p.y, p.size
                    );

                    gradient.addColorStop(
                        0,
                        `rgba(${r}, ${g}, ${b}, ${p.life * 0.20})`
                    );

                    gradient.addColorStop(
                        0.45,
                        `rgba(${r}, ${g}, ${b}, ${p.life * 0.09})`
                    );

                    gradient.addColorStop(
                        1,
                        `rgba(${r}, ${g}, ${b}, 0)`
                    );

                    ctx.fillStyle = gradient;
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
                    ctx.fill();
                }

                animationFrame = win.requestAnimationFrame(animate);
            }

            win.addEventListener("pointermove", handleMouseMove);
            win.addEventListener("pointerdown", handleClick);
            win.addEventListener("scroll", handleScroll, true);
            win.addEventListener("resize", resizeCanvas);

            parent.__taskpilotSmokeCleanup = () => {

                win.removeEventListener("pointermove", handleMouseMove);
                win.removeEventListener("pointerdown", handleClick);
                win.removeEventListener("scroll", handleScroll, true);
                win.removeEventListener("resize", resizeCanvas);

                win.cancelAnimationFrame(animationFrame);
                canvas.remove();
                particles = [];
            };

            animate();

        } catch (error) {
            console.error("TaskPilot animation error:", error);
        }
    })();
    </script>
    </body>
    </html>
    """

    components.html(
        smoke_html,
        height=0,
        width=0,
        scrolling=False
    )


# ================================================
# MODERN UI THEME
# ================================================

st.markdown("""
<style>

.stApp {
    background-color: #101827;
    color: #F1F5F9;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.8rem;
    padding-bottom: 2.5rem;
}

h1, h2, h3 {
    color: #F8FAFC !important;
    font-weight: 800 !important;
}

.stApp p,
.stApp label,
.stApp li {
    color: #CBD5E1;
}

[data-testid="stCaptionContainer"] p {
    color: #A9B9CC !important;
}

section[data-testid="stSidebar"] {
    background-color: #172338;
    border-right: 1px solid #2D405B;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2 {
    color: #67E8F9 !important;
}

section[data-testid="stSidebar"] p {
    color: #CBD5E1 !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    color: #E2E8F0 !important;
    font-weight: 600;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1E304A, #19283D);
    border: 1px solid #354D6D;
    border-radius: 15px;
    padding: 19px;
    box-shadow: 0 5px 16px rgba(0,0,0,0.18);
    transition: all 0.25s ease;
}

div[data-testid="stMetric"]:hover {
    border-color: #38BDF8;
    transform: translateY(-3px);
}

div[data-testid="stMetricLabel"] {
    color: #B8C7DA !important;
}

div[data-testid="stMetricValue"] {
    color: #67E8F9 !important;
    font-weight: 800 !important;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(110deg, #2563EB, #0891B2);
    color: #FFFFFF !important;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 42px;
    transition: all 0.25s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(110deg, #1D4ED8, #0E7490);
    box-shadow: 0 5px 18px rgba(14,165,233,0.3);
    transform: translateY(-2px);
}

.stTextInput input,
.stTextArea textarea {
    background-color: #1D2B42 !important;
    color: #F8FAFC !important;
    border: 1px solid #405674 !important;
    border-radius: 9px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #94A3B8 !important;
}

div[data-baseweb="select"] {
    background-color: #1D2B42;
    border-radius: 9px;
}

div[data-baseweb="select"] * {
    color: #F1F5F9;
}

div[data-testid="stDateInput"] input,
div[data-testid="stTimeInput"] input {
    background-color: #1D2B42 !important;
    color: #F8FAFC !important;
    border-radius: 9px !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #19283D;
    border: 1px solid #354D6D;
    border-radius: 14px;
    padding: 8px;
    transition: all 0.25s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: #38BDF8;
    transform: translateY(-2px);
}

.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 7px 15px;
    border-radius: 30px;
    font-size: 13px;
    font-weight: 800;
    margin: 5px 0;
    border: 1px solid transparent;
}

.status-pending {
    color: #FDE68A;
    background: rgba(245,158,11,0.17);
    border-color: #D97706;
}

.status-completed {
    color: #86EFAC;
    background: rgba(34,197,94,0.17);
    border-color: #16A34A;
}

.status-overdue {
    color: #FCA5A5;
    background: rgba(239,68,68,0.17);
    border-color: #DC2626;
}

.priority-high {
    color: #FDA4AF;
    background: rgba(244,63,94,0.16);
    border-color: #E11D48;
}

.priority-medium {
    color: #FDBA74;
    background: rgba(249,115,22,0.16);
    border-color: #EA580C;
}

.priority-low {
    color: #93C5FD;
    background: rgba(59,130,246,0.16);
    border-color: #2563EB;
}

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

div[data-testid="stVerticalBlockBorderWrapper"],
div[data-testid="stMetric"] {
    animation: fadeInUp 0.45s ease both;
}

.stCheckbox label {
    color: #E2E8F0 !important;
}

div[data-testid="stProgress"] > div {
    background-color: #334155;
    border-radius: 20px;
    height: 12px;
}

div[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, #2563EB, #22D3EE);
    border-radius: 20px;
}

div[data-testid="stAlert"] {
    border-radius: 11px;
}

hr {
    border-color: #344B6B !important;
}

div[data-testid="stForm"] {
    background-color: #172338;
    border: 1px solid #354D6D;
    border-radius: 14px;
    padding: 20px;
}

footer {
    visibility: hidden;
}

button, input, textarea {
    transition: all 0.2s ease;
}

</style>
""", unsafe_allow_html=True)


add_smoke_animation()


# ================================================
# PRIORITY SUGGESTION
# ================================================

def suggest_priority(task_text):

    text = str(task_text or "").lower()

    high_keywords = [
        "exam", "examination", "test", "quiz",
        "assessment", "interview", "job interview",
        "technical interview", "hr interview",
        "placement", "campus placement", "urgent",
        "asap", "immediately", "emergency",
        "critical", "important", "deadline",
        "submission", "project submission",
        "project deadline", "job application deadline",
        "interview preparation", "client deadline"
    ]

    low_keywords = [
        "someday", "optional", "whenever",
        "no hurry", "not important", "if possible",
        "leisure", "hobby", "free time",
        "watch a movie", "play games"
    ]

    if any(word in text for word in high_keywords):
        return "High"

    if any(word in text for word in low_keywords):
        return "Low"

    return "Medium"


def update_create_priority():

    task_text = st.session_state.get("task_input", "")

    st.session_state["create_priority"] = suggest_priority(
        task_text
    )


# ================================================
# DISPLAY HELPERS
# ================================================

def display_status_badge(status):

    styles = {
        "Pending": ("status-pending", "🟡", "PENDING"),
        "Completed": ("status-completed", "🟢", "COMPLETED"),
        "Overdue": ("status-overdue", "🔴", "OVERDUE")
    }

    css_class, emoji, label = styles.get(
        status,
        ("status-pending", "🟡", str(status).upper())
    )

    st.markdown(
        f'<span class="status-badge {css_class}">'
        f'{emoji} {label}</span>',
        unsafe_allow_html=True
    )


def display_priority_badge(priority):

    priority = str(priority or "medium").capitalize()

    styles = {
        "High": ("priority-high", "🔴", "HIGH PRIORITY"),
        "Medium": ("priority-medium", "🟠", "MEDIUM PRIORITY"),
        "Low": ("priority-low", "🔵", "LOW PRIORITY")
    }

    css_class, emoji, label = styles.get(
        priority,
        styles["Medium"]
    )

    st.markdown(
        f'<span class="status-badge {css_class}">'
        f'{emoji} {label}</span>',
        unsafe_allow_html=True
    )


def task_priority(task):
    return str(task.get("priority") or "medium").capitalize()


def task_status(task):
    return get_task_status(task)


def get_task_date(task):

    value = task.get("due_date")

    if not value:
        return "Not set"

    return str(value)


def get_task_time(task):

    value = task.get("due_time")

    if not value:
        return "Not set"

    return str(value)


def get_task_created_sort_value(task):

    return str(task.get("created_at") or "")


def normalize_groups(group_rows):

    groups = []

    for row in group_rows or []:

        group = row.get("groups")

        if isinstance(group, list):
            group = group[0] if group else None

        if group:
            groups.append(group)

    return groups


def normalize_profile(profile):

    if isinstance(profile, list):
        return profile[0] if profile else {}

    return profile or {}


def load_workspace_tasks(client, user_id, group_id):

    if group_id is None:
        return get_personal_tasks(client, user_id) or []

    return get_group_tasks(client, group_id) or []


# ================================================
# APPLICATION HEADER
# ================================================

st.title("🚀 TaskPilot AI")

st.markdown("### Your Personal AI-Powered Task Manager")

st.caption(
    "Organize your work  •  Manage deadlines  •  Improve productivity"
)

st.divider()


# ================================================
# AUTHENTICATION
# ================================================

authenticated, client, user = render_auth_ui()

if not authenticated:
    st.stop()


user_id = str(user.id)
user_email = getattr(user, "email", "") or ""

user_metadata = getattr(user, "user_metadata", {}) or {}

user_name = (
    user_metadata.get("full_name")
    or user_email.split("@")[0]
    or "User"
)


# ================================================
# LOAD GROUPS
# ================================================

try:

    group_rows = get_my_groups(client) or []
    groups = normalize_groups(group_rows)

except Exception as error:

    st.error(f"Unable to load your groups: {error}")
    groups = []


# ================================================
# SIDEBAR NAVIGATION
# ================================================

st.sidebar.title("🚀 TaskPilot AI")

st.sidebar.caption("PERSONAL PRODUCTIVITY MANAGER")

st.sidebar.divider()

st.sidebar.markdown(f"👤 **{user_name}**")

st.sidebar.caption(user_email)

st.sidebar.divider()

menu = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Create Task",
        "View Tasks",
        "Groups",
        "Notifications",
        "My Profile"
    ]
)

st.sidebar.divider()

workspace_options = {
    "Personal Tasks": None
}

for group in groups:

    workspace_options[
        f"👥 {group.get('name', 'Unnamed Group')}"
    ] = group.get("id")


selected_workspace = st.sidebar.selectbox(
    "SELECT WORKSPACE",
    list(workspace_options.keys())
)

selected_group_id = workspace_options[selected_workspace]

st.sidebar.caption(
    "Tasks shown in Dashboard and View Tasks follow the selected workspace."
)

st.sidebar.divider()

try:

    unread_count = get_unread_count(client)

    st.sidebar.metric(
        "Unread Notifications",
        unread_count
    )

except Exception:
    pass

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):
    handle_logout()


st.sidebar.divider()

st.sidebar.markdown("**Stay organized. Stay productive.**")

st.sidebar.caption("Smart Task Management")


# ================================================
# LOAD SELECTED WORKSPACE TASKS
# ================================================

try:

    tasks = load_workspace_tasks(
        client,
        user_id,
        selected_group_id
    )

except Exception as error:

    st.error(f"Unable to load tasks: {error}")
    tasks = []


# ================================================
# DASHBOARD
# ================================================

if menu == "Dashboard":

    st.header("📊 Dashboard Overview")

    st.caption(
        f"Workspace: {selected_workspace}"
    )

    total_tasks = len(tasks)

    pending_tasks = sum(
        1 for task in tasks
        if task_status(task) == "Pending"
    )

    completed_tasks = sum(
        1 for task in tasks
        if task_status(task) == "Completed"
    )

    overdue_tasks = sum(
        1 for task in tasks
        if task_status(task) == "Overdue"
    )

    high_priority = sum(
        1 for task in tasks
        if task_priority(task) == "High"
    )

    medium_priority = sum(
        1 for task in tasks
        if task_priority(task) == "Medium"
    )

    low_priority = sum(
        1 for task in tasks
        if task_priority(task) == "Low"
    )

    st.subheader("📌 Task Statistics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tasks", total_tasks)
    col2.metric("Pending Tasks", pending_tasks)
    col3.metric("Completed Tasks", completed_tasks)
    col4.metric("Overdue Tasks", overdue_tasks)

    st.divider()

    st.subheader("🎯 Priority Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("🔴 High Priority", high_priority)
    col2.metric("🟠 Medium Priority", medium_priority)
    col3.metric("🔵 Low Priority", low_priority)

    st.divider()

    st.header("📋 All Tasks")

    if tasks:

        for task in tasks:

            with st.container(border=True):

                st.markdown(f"**{task.get('title', 'Untitled')}**")

                st.caption(
                    f"📅 {get_task_date(task)}  |  "
                    f"🕒 {get_task_time(task)}"
                )

                display_priority_badge(task_priority(task))
                display_status_badge(task_status(task))

                if task.get("description"):
                    st.caption(task["description"])

                if selected_group_id:
                    st.caption(
                        f"Assigned to: {task.get('assigned_to') or 'Unassigned'}"
                    )

    else:

        st.info("No tasks available in this workspace yet.")

    st.divider()

    st.header("📈 Productivity Analytics")

    def display_bar_chart(title, categories, values):

        chart_data = [
            {"Category": category, "Tasks": int(value)}
            for category, value in zip(categories, values)
        ]

        maximum_value = max(values, default=0)

        chart_spec = {
            "data": {"values": chart_data},
            "layer": [
                {
                    "mark": {
                        "type": "bar",
                        "color": "#22D3EE",
                        "cornerRadiusTopLeft": 7,
                        "cornerRadiusTopRight": 7,
                        "tooltip": True
                    },
                    "encoding": {
                        "x": {
                            "field": "Category",
                            "type": "nominal",
                            "sort": categories,
                            "axis": {
                                "title": None,
                                "labelAngle": 0,
                                "labelColor": "#E2E8F0"
                            }
                        },
                        "y": {
                            "field": "Tasks",
                            "type": "quantitative",
                            "scale": {
                                "domain": [0, max(1, maximum_value + 1)]
                            },
                            "axis": {
                                "title": "Number of Tasks",
                                "format": "d",
                                "tickMinStep": 1,
                                "labelColor": "#CBD5E1",
                                "titleColor": "#CBD5E1",
                                "gridColor": "#344B6B"
                            }
                        }
                    }
                },
                {
                    "mark": {
                        "type": "text",
                        "dy": -10,
                        "fontSize": 15,
                        "fontWeight": "bold",
                        "color": "#FFFFFF"
                    },
                    "encoding": {
                        "x": {
                            "field": "Category",
                            "type": "nominal",
                            "sort": categories
                        },
                        "y": {
                            "field": "Tasks",
                            "type": "quantitative"
                        },
                        "text": {
                            "field": "Tasks",
                            "type": "quantitative"
                        }
                    }
                }
            ],
            "height": 300,
            "background": "#19283D",
            "config": {
                "view": {"stroke": None}
            }
        }

        st.subheader(title)

        st.vega_lite_chart(
            spec=chart_spec,
            use_container_width=True
        )

    display_bar_chart(
        "📊 Task Status Distribution",
        ["Completed", "Pending", "Overdue"],
        [completed_tasks, pending_tasks, overdue_tasks]
    )

    st.divider()

    display_bar_chart(
        "🎯 Priority Distribution",
        ["High", "Medium", "Low"],
        [high_priority, medium_priority, low_priority]
    )

    st.divider()

    st.header("🏆 Task Completion Rate")

    completion_rate = (
        completed_tasks / total_tasks * 100
        if total_tasks > 0
        else 0
    )

    col1, col2 = st.columns([1, 2])

    col1.metric(
        "Overall Completion Rate",
        f"{completion_rate:.1f}%"
    )

    with col2:

        st.progress(completion_rate / 100)

        st.caption(
            f"You have completed {completed_tasks} "
            f"out of {total_tasks} tasks."
        )


# ================================================
# CREATE TASK
# ================================================

elif menu == "Create Task":

    st.header("➕ Create New Task")

    st.caption(
        "Describe your task naturally. TaskPilot AI will extract its details."
    )

    if selected_group_id:
        st.info(f"Creating a task in: {selected_workspace}")
    else:
        st.info("Creating a personal task.")

    st.divider()

    if "create_priority" not in st.session_state:
        st.session_state["create_priority"] = "Medium"

    user_input = st.text_input(
        "Describe your task",
        placeholder=(
            "Remind me to complete an urgent Java project tomorrow at 10 AM"
        ),
        key="task_input",
        on_change=update_create_priority
    )

    suggested_priority = suggest_priority(user_input)

    st.info(
        f"🤖 TaskPilot AI suggests: {suggested_priority} Priority"
    )

    selected_priority = st.selectbox(
        "Select Task Priority",
        ["High", "Medium", "Low"],
        key="create_priority"
    )

    st.caption("You can manually change the suggested priority.")

    group_members = []

    if selected_group_id:

        try:

            group_members = get_group_members_with_profiles(
                client,
                selected_group_id
            ) or []

        except Exception as error:

            st.error(f"Unable to load group members: {error}")

    assignment_options = {"Unassigned": None}

    for member in group_members:

        member_id = member.get("id") or member.get("user_id")

        if member_id:

            member_name = (
                member.get("full_name")
                or f"Member {str(member_id)[:8]}"
            )

            assignment_options[
                f"{member_name} ({str(member_id)[:8]})"
            ] = member_id

    assigned_to = None

    if selected_group_id and len(assignment_options) > 1:

        selected_assignee = st.selectbox(
            "Assign Task To",
            list(assignment_options.keys())
        )

        assigned_to = assignment_options[selected_assignee]

    st.divider()

    if st.button(
        "➕ Create Task",
        use_container_width=True
    ):

        if not user_input.strip():

            st.error("Please enter a task description.")

        else:

            try:

                details = extract_task_details(user_input)

                add_task(
                    client=client,
                    user_id=user_id,
                    title=details["title"],
                    description=details["description"],
                    due_date=details["due_date"],
                    due_time=details["due_time"],
                    priority=selected_priority.lower(),
                    group_id=selected_group_id,
                    assigned_to=assigned_to
                )

                st.success("Task created successfully!")

                st.subheader("Created Task Details")

                st.write(f"**Task:** {details['title']}")
                st.write(f"**Date:** {details['due_date'] or 'Not set'}")
                st.write(f"**Time:** {details['due_time'] or 'Not set'}")
                st.write(f"**Priority:** {selected_priority}")

                if selected_group_id:
                    st.write(f"**Workspace:** {selected_workspace}")

                st.balloons()

            except Exception as error:

                st.error(f"Unable to create task: {error}")


# ================================================
# VIEW AND MANAGE TASKS
# ================================================

elif menu == "View Tasks":

    st.header("📋 Manage Your Tasks")

    st.caption(
        f"Workspace: {selected_workspace}"
    )

    if not tasks:

        st.info("No tasks found. Create your first task!")

    else:

        search_query = st.text_input(
            "🔍 Search Tasks",
            placeholder="Search by task title or description..."
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            status_filter = st.selectbox(
                "Filter by Status",
                ["All Tasks", "Pending", "Overdue", "Completed"]
            )

        with col2:

            priority_filter = st.selectbox(
                "Filter by Priority",
                ["All Priorities", "High", "Medium", "Low"]
            )

        with col3:

            sort_option = st.selectbox(
                "Sort Tasks",
                [
                    "Newest First",
                    "Oldest First",
                    "High to Low Priority",
                    "Low to High Priority"
                ]
            )

        filter_by_date = st.checkbox("Filter by Due Date")

        selected_date = None

        if filter_by_date:
            selected_date = st.date_input("Select Due Date")

        st.divider()

        filtered_tasks = []

        for task in tasks:

            current_status = task_status(task)
            current_priority = task_priority(task)

            if search_query.strip():

                search_text = search_query.lower()

                title = str(task.get("title") or "").lower()

                description = str(
                    task.get("description") or ""
                ).lower()

                if (
                    search_text not in title
                    and search_text not in description
                ):
                    continue

            if (
                status_filter != "All Tasks"
                and current_status != status_filter
            ):
                continue

            if (
                priority_filter != "All Priorities"
                and current_priority != priority_filter
            ):
                continue

            if filter_by_date:

                if get_task_date(task) != selected_date.isoformat():
                    continue

            filtered_tasks.append(task)

        priority_order = {
            "High": 1,
            "Medium": 2,
            "Low": 3
        }

        if sort_option == "Oldest First":

            filtered_tasks.sort(
                key=get_task_created_sort_value
            )

        elif sort_option == "High to Low Priority":

            filtered_tasks.sort(
                key=lambda task: (
                    priority_order.get(task_priority(task), 2),
                    get_task_created_sort_value(task)
                ),
                reverse=False
            )

        elif sort_option == "Low to High Priority":

            filtered_tasks.sort(
                key=lambda task: (
                    -priority_order.get(task_priority(task), 2),
                    get_task_created_sort_value(task)
                )
            )

        else:

            filtered_tasks.sort(
                key=get_task_created_sort_value,
                reverse=True
            )

        st.write(
            f"**Showing {len(filtered_tasks)} "
            f"of {len(tasks)} tasks**"
        )

        if not filtered_tasks:

            st.warning("No matching tasks found.")

        for task in filtered_tasks:

            task_id = task["id"]

            current_status = task_status(task)
            current_priority = task_priority(task)

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.subheader(task.get("title", "Untitled"))

                    st.write(f"**Task ID:** `{task_id}`")

                    st.write(f"**Due Date:** {get_task_date(task)}")

                    st.write(f"**Due Time:** {get_task_time(task)}")

                    st.write(
                        f"**Description:** "
                        f"{task.get('description') or 'No description'}"
                    )

                    display_priority_badge(current_priority)
                    display_status_badge(current_status)

                    if selected_group_id:

                        st.caption(
                            f"Assigned user ID: "
                            f"{task.get('assigned_to') or 'Unassigned'}"
                        )

                with col2:

                    # COMPLETE TASK

                    if task.get("status") == "pending":

                        if st.button(
                            "✅ Complete",
                            key=f"complete_{task_id}",
                            use_container_width=True
                        ):

                            try:

                                complete_task(client, task_id)

                                st.success("Task completed!")

                                st.rerun()

                            except Exception as error:

                                st.error(
                                    f"Unable to complete task: {error}"
                                )

                    # EDIT TASK

                    if st.button(
                        "✏️ Edit",
                        key=f"edit_{task_id}",
                        use_container_width=True
                    ):

                        st.session_state["editing_task_id"] = task_id

                        st.rerun()

                    # ASSIGN TASK

                    if selected_group_id:

                        if st.button(
                            "👥 Assign",
                            key=f"assign_{task_id}",
                            use_container_width=True
                        ):

                            st.session_state["assigning_task_id"] = task_id

                            st.rerun()

                    # DELETE TASK

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{task_id}",
                        use_container_width=True
                    ):

                        try:

                            delete_task(client, task_id)

                            st.success("Task deleted!")

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Unable to delete task: {error}"
                            )


    # ============================================
    # EDIT TASK FORM
    # ============================================

    editing_task_id = st.session_state.get("editing_task_id")

    if editing_task_id:

        task_to_edit = next(
            (
                task for task in tasks
                if str(task.get("id")) == str(editing_task_id)
            ),
            None
        )

        if task_to_edit:

            st.divider()

            st.header("✏️ Edit Task")

            with st.form("edit_task_form"):

                new_title = st.text_input(
                    "Task Title",
                    value=task_to_edit.get("title") or ""
                )

                new_description = st.text_area(
                    "Description",
                    value=task_to_edit.get("description") or ""
                )

                existing_date = task_to_edit.get("due_date")
                existing_time = task_to_edit.get("due_time")

                if existing_date:
                    date_value = date.fromisoformat(str(existing_date))
                else:
                    date_value = date.today()

                if existing_time:
                    time_value = time.fromisoformat(
                        str(existing_time)
                    )
                else:
                    time_value = time(12, 0)

                new_date = st.date_input(
                    "Due Date",
                    value=date_value
                )

                new_time = st.time_input(
                    "Due Time",
                    value=time_value
                )

                edit_suggestion = suggest_priority(
                    new_title + " " + new_description
                )

                st.info(
                    f"🤖 Suggested priority: {edit_suggestion}"
                )

                current_priority = task_priority(task_to_edit)

                edit_priority = st.selectbox(
                    "Task Priority",
                    ["High", "Medium", "Low"],
                    index=[
                        "High", "Medium", "Low"
                    ].index(
                        current_priority
                        if current_priority in [
                            "High", "Medium", "Low"
                        ]
                        else "Medium"
                    )
                )

                col1, col2 = st.columns(2)

                with col1:
                    save_changes = st.form_submit_button(
                        "💾 Save Changes",
                        use_container_width=True
                    )

                with col2:
                    cancel_edit = st.form_submit_button(
                        "Cancel",
                        use_container_width=True
                    )

            if save_changes:

                if not new_title.strip():

                    st.error("Task title cannot be empty.")

                else:

                    try:

                        update_task(
                            client=client,
                            task_id=editing_task_id,
                            title=new_title.strip(),
                            description=new_description,
                            due_date=new_date.isoformat(),
                            due_time=new_time.strftime("%H:%M"),
                            priority=edit_priority.lower()
                        )

                        st.success("Task updated successfully!")

                        del st.session_state["editing_task_id"]

                        st.rerun()

                    except Exception as error:

                        st.error(f"Unable to update task: {error}")

            if cancel_edit:

                del st.session_state["editing_task_id"]

                st.rerun()

        else:

            del st.session_state["editing_task_id"]


    # ============================================
    # ASSIGN TASK FORM
    # ============================================

    assigning_task_id = st.session_state.get("assigning_task_id")

    if assigning_task_id and selected_group_id:

        st.divider()

        st.header("👥 Assign Group Task")

        try:

            members = get_group_members_with_profiles(
                client,
                selected_group_id
            ) or []

            member_options = {"Unassigned": None}

            for member in members:

                member_id = member.get("id") or member.get("user_id")

                if member_id:

                    name = member.get("full_name") or "Group Member"

                    member_options[
                        f"{name} ({str(member_id)[:8]})"
                    ] = member_id

            with st.form("assign_task_form"):

                selected_member = st.selectbox(
                    "Choose Group Member",
                    list(member_options.keys())
                )

                assign_submit = st.form_submit_button(
                    "Save Assignment",
                    use_container_width=True
                )

                cancel_assignment = st.form_submit_button(
                    "Cancel",
                    use_container_width=True
                )

            if assign_submit:

                try:

                    assign_task(
                        client,
                        assigning_task_id,
                        member_options[selected_member]
                    )

                    st.success("Task assignment updated!")

                    del st.session_state["assigning_task_id"]

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to assign task: {error}"
                    )

            if cancel_assignment:

                del st.session_state["assigning_task_id"]

                st.rerun()

        except Exception as error:

            st.error(f"Unable to load group members: {error}")


# ================================================
# GROUP MANAGEMENT
# ================================================

elif menu == "Groups":

    st.header("👥 Group Management")

    st.caption(
        "Create a group, invite others and collaborate on shared tasks."
    )

    create_tab, join_tab, members_tab = st.tabs(
        ["Create Group", "Join Group", "My Groups"]
    )

    # CREATE GROUP

    with create_tab:

        st.subheader("➕ Create a New Group")

        with st.form("create_group_form"):

            group_name = st.text_input(
                "Group Name",
                placeholder="Example: College Project Team"
            )

            create_submit = st.form_submit_button(
                "Create Group",
                use_container_width=True
            )

        if create_submit:

            if not group_name.strip():

                st.error("Please enter a group name.")

            else:

                try:

                    create_group(client, group_name.strip())

                    st.success("Group created successfully!")

                    st.info(
                        "You are the administrator of this group."
                    )

                    st.rerun()

                except Exception as error:

                    st.error(f"Unable to create group: {error}")

    # JOIN GROUP

    with join_tab:

        st.subheader("🔗 Join an Existing Group")

        with st.form("join_group_form"):

            invite_code = st.text_input(
                "Group Invite Code",
                placeholder="Enter your 8-character invite code"
            )

            join_submit = st.form_submit_button(
                "Join Group",
                use_container_width=True
            )

        if join_submit:

            if not invite_code.strip():

                st.error("Please enter an invite code.")

            else:

                try:

                    join_group(client, invite_code.strip())

                    st.success("You joined the group successfully!")

                    st.rerun()

                except Exception as error:

                    st.error(f"Unable to join group: {error}")

    # MY GROUPS

    with members_tab:

        st.subheader("📋 Your Groups")

        if not groups:

            st.info("You have not joined any groups yet.")

        else:

            for group in groups:

                with st.container(border=True):

                    st.markdown(
                        f"### 👥 {group.get('name', 'Unnamed Group')}"
                    )

                    st.write(
                        f"**Invite Code:** "
                        f"`{group.get('invite_code', 'Unavailable')}`"
                    )

                    st.caption(
                        "Share this code with people you want to invite."
                    )

                    st.write(
                        f"**Group ID:** `{group.get('id')}`"
                    )

                    try:

                        members = get_group_members_with_profiles(
                            client,
                            group.get("id")
                        ) or []

                        st.write(f"**Members:** {len(members)}")

                        for member in members:

                            member_name = (
                                member.get("full_name")
                                or "Group Member"
                            )

                            role = member.get("role", "member")

                            st.caption(
                                f"👤 {member_name} — {role.capitalize()}"
                            )

                    except Exception as error:

                        st.warning(
                            f"Could not load members: {error}"
                        )


# ================================================
# NOTIFICATIONS
# ================================================

elif menu == "Notifications":

    st.header("🔔 Notifications")

    st.caption(
        "Stay updated about group task activity."
    )

    try:

        notifications = get_my_notifications(
            client,
            limit=50
        ) or []

        unread = sum(
            1 for item in notifications
            if not item.get("is_read", False)
        )

        col1, col2 = st.columns(2)

        col1.metric("Total Notifications", len(notifications))
        col2.metric("Unread Notifications", unread)

        if unread > 0:

            if st.button(
                "✓ Mark All as Read",
                use_container_width=True
            ):

                mark_all_as_read(client)

                st.success("All notifications marked as read.")

                st.rerun()

        st.divider()

        if not notifications:

            st.info("You have no notifications yet.")

        else:

            for notification_item in notifications:

                with st.container(border=True):

                    title = notification_item.get(
                        "title",
                        "Notification"
                    )

                    message = notification_item.get(
                        "message",
                        ""
                    )

                    created_at = notification_item.get(
                        "created_at",
                        ""
                    )

                    is_read = notification_item.get(
                        "is_read",
                        False
                    )

                    if is_read:
                        st.markdown(f"**{title}**")
                    else:
                        st.markdown(f"### 🔵 {title}")

                    st.write(message)

                    st.caption(str(created_at))

                    if not is_read:

                        notification_id = notification_item.get("id")

                        if st.button(
                            "Mark as Read",
                            key=f"read_{notification_id}"
                        ):

                            mark_notification_as_read(
                                client,
                                notification_id
                            )

                            st.rerun()

    except Exception as error:

        st.error(f"Unable to load notifications: {error}")


# ================================================
# MY PROFILE
# ================================================

elif menu == "My Profile":

    st.header("👤 My Profile")

    st.caption(
        "View and update your account information."
    )

    try:

        profile = normalize_profile(
            get_my_profile(client, user_id)
        )

        current_name = (
            profile.get("full_name")
            or user_name
        )

        current_email = (
            profile.get("email")
            or user_email
        )

        st.subheader("Account Information")

        st.write(f"**Email:** {current_email}")

        st.write(f"**User ID:** `{user_id}`")

        st.divider()

        st.subheader("Update Profile")

        with st.form("profile_form"):

            new_name = st.text_input(
                "Full Name",
                value=current_name
            )

            save_profile = st.form_submit_button(
                "💾 Save Profile",
                use_container_width=True
            )

        if save_profile:

            if not new_name.strip():

                st.error("Name cannot be empty.")

            else:

                try:

                    update_my_profile(
                        client,
                        user_id,
                        new_name.strip()
                    )

                    st.success("Profile updated successfully!")

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to update profile: {error}"
                    )

    except Exception as error:

        st.error(f"Unable to load profile: {error}")


# ================================================
# APPLICATION FOOTER
# ================================================

st.divider()

st.caption(
    "🚀 TaskPilot AI  |  Smart Task Management & Productivity"
)

st.caption(
    "Built with Python, Streamlit and Supabase"
)
