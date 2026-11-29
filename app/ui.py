
import sys
from pathlib import Path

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

from datetime import date, time

from app.database import initialize_db, get_connection
from app.ai_processor import extract_task_details

from app.task_manager import (
    add_task,
    complete_task,
    delete_task,
    update_task
)

from app.scheduler import start_scheduler
from app.task_status import get_task_status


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
# FULL-PAGE INTERACTIVE SMOKE ANIMATION
# ================================================

def add_smoke_animation():

    smoke_html = """
    <!DOCTYPE html>
    <html>
    <body>
    <script>
    (() => {

        try {

            const parent = window.parent;
            const doc = parent.document;
            const win = parent;

            // Clean up previous animation on Streamlit reruns
            if (parent.__taskpilotSmokeCleanup) {
                parent.__taskpilotSmokeCleanup();
            }

            const oldCanvas = doc.getElementById(
                "taskpilot-smoke-canvas"
            );

            if (oldCanvas) {
                oldCanvas.remove();
            }

            // Create transparent full-page canvas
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
                [34, 211, 238],   // Cyan
                [59, 130, 246],   // Blue
                [99, 102, 241],   // Indigo
                [168, 85, 247]    // Purple
            ];

            // --------------------------------
            // RESIZE CANVAS
            // --------------------------------

            function resizeCanvas() {

                const ratio = Math.min(
                    win.devicePixelRatio || 1,
                    2
                );

                width = win.innerWidth;
                height = win.innerHeight;

                canvas.width = width * ratio;
                canvas.height = height * ratio;

                ctx.setTransform(
                    ratio, 0, 0, ratio, 0, 0
                );
            }

            resizeCanvas();

            // --------------------------------
            // CREATE SMOKE PARTICLES
            // --------------------------------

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

                    x: x,
                    y: y,

                    vx: Math.cos(angle) * speed,
                    vy: Math.sin(angle) * speed - 0.4,

                    size: burst
                        ? Math.random() * 55 + 25
                        : Math.random() * 38 + 18,

                    life: 1,

                    decay: burst
                        ? Math.random() * 0.009 + 0.006
                        : Math.random() * 0.012 + 0.009,

                    color: color
                });
            }

            // --------------------------------
            // MOUSE MOVEMENT
            // --------------------------------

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

            // --------------------------------
            // CLICK SMOKE BURST
            // --------------------------------

            function handleClick(event) {

                for (let i = 0; i < 28; i++) {

                    createParticle(
                        event.clientX,
                        event.clientY,
                        true
                    );
                }
            }

            // --------------------------------
            // SCROLL SMOKE
            // --------------------------------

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

            // --------------------------------
            // ANIMATION LOOP
            // --------------------------------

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
                        p.x,
                        p.y,
                        0,
                        p.x,
                        p.y,
                        p.size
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

                    ctx.arc(
                        p.x,
                        p.y,
                        p.size,
                        0,
                        Math.PI * 2
                    );

                    ctx.fill();
                }

                animationFrame = win.requestAnimationFrame(animate);
            }

            // --------------------------------
            // EVENT LISTENERS
            // --------------------------------

            win.addEventListener(
                "pointermove",
                handleMouseMove
            );

            win.addEventListener(
                "pointerdown",
                handleClick
            );

            win.addEventListener(
                "scroll",
                handleScroll,
                true
            );

            win.addEventListener(
                "resize",
                resizeCanvas
            );

            // --------------------------------
            // CLEANUP ON STREAMLIT RERUN
            // --------------------------------

            parent.__taskpilotSmokeCleanup = () => {

                win.removeEventListener(
                    "pointermove",
                    handleMouseMove
                );

                win.removeEventListener(
                    "pointerdown",
                    handleClick
                );

                win.removeEventListener(
                    "scroll",
                    handleScroll,
                    true
                );

                win.removeEventListener(
                    "resize",
                    resizeCanvas
                );

                win.cancelAnimationFrame(animationFrame);

                canvas.remove();

                particles = [];
            };

            animate();

        } catch (error) {

            console.error(
                "TaskPilot smoke animation could not start:",
                error
            );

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
# MODERN UI THEME + ANIMATIONS
# ================================================

st.markdown("""
<style>

/* GLOBAL APPLICATION */

.stApp {
    background-color: #101827;
    color: #F1F5F9;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.8rem;
    padding-bottom: 2.5rem;
}

/* HEADINGS */

h1 {
    color: #F8FAFC !important;
    font-weight: 800 !important;
    letter-spacing: -0.8px;
}

h2 {
    color: #E2E8F0 !important;
    font-weight: 750 !important;
}

h3 {
    color: #E2E8F0 !important;
    font-weight: 700 !important;
}

/* GENERAL TEXT */

.stApp p,
.stApp label,
.stApp li {
    color: #CBD5E1;
}

[data-testid="stCaptionContainer"] p {
    color: #A9B9CC !important;
}

/* SIDEBAR */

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

/* METRIC CARDS */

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
    box-shadow: 0 8px 22px rgba(34,211,238,0.12);
}

div[data-testid="stMetricLabel"] {
    color: #B8C7DA !important;
}

div[data-testid="stMetricValue"] {
    color: #67E8F9 !important;
    font-weight: 800 !important;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(110deg, #2563EB, #0891B2);
    color: #FFFFFF !important;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 42px;
    transition: all 0.25s ease !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(110deg, #1D4ED8, #0E7490);
    color: #FFFFFF !important;
    box-shadow: 0 5px 18px rgba(14,165,233,0.3);
    transform: translateY(-2px);
}

.stButton > button:active,
.stFormSubmitButton > button:active {
    transform: scale(0.97);
}

/* INPUT FIELDS */

.stTextInput input,
.stTextArea textarea {
    background-color: #1D2B42 !important;
    color: #F8FAFC !important;
    border: 1px solid #405674 !important;
    border-radius: 9px !important;
    transition: all 0.2s ease;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #94A3B8 !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #22D3EE !important;
    box-shadow: 0 0 0 2px rgba(34,211,238,0.15) !important;
}

/* SELECT BOXES */

div[data-baseweb="select"] {
    background-color: #1D2B42;
    border-radius: 9px;
}

div[data-baseweb="select"] * {
    color: #F1F5F9;
}

/* DATE AND TIME INPUTS */

div[data-testid="stDateInput"] input,
div[data-testid="stTimeInput"] input {
    background-color: #1D2B42 !important;
    color: #F8FAFC !important;
    border-radius: 9px !important;
}

/* TASK CONTAINERS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #19283D;
    border: 1px solid #354D6D;
    border-radius: 14px;
    padding: 8px;
    transition: transform 0.25s ease,
                border-color 0.25s ease,
                box-shadow 0.25s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: #38BDF8;
    transform: translateY(-3px);
    box-shadow: 0 9px 24px rgba(0,0,0,0.22);
}

/* STATUS BADGES */

.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 7px 15px;
    border-radius: 30px;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.3px;
    margin: 5px 0;
    border: 1px solid transparent;
    transition: all 0.25s ease;
}

.status-badge:hover {
    transform: translateY(-3px) scale(1.03);
    filter: brightness(1.15);
}

.status-pending {
    color: #FDE68A;
    background: rgba(245, 158, 11, 0.17);
    border-color: #D97706;
    box-shadow: 0 0 12px rgba(245, 158, 11, 0.12);
}

.status-completed {
    color: #86EFAC;
    background: rgba(34, 197, 94, 0.17);
    border-color: #16A34A;
    box-shadow: 0 0 12px rgba(34, 197, 94, 0.12);
}

.status-overdue {
    color: #FCA5A5;
    background: rgba(239, 68, 68, 0.17);
    border-color: #DC2626;
    box-shadow: 0 0 14px rgba(239, 68, 68, 0.15);
}

/* PRIORITY BADGES */

.priority-high {
    color: #FDA4AF;
    background: rgba(244, 63, 94, 0.16);
    border-color: #E11D48;
}

.priority-medium {
    color: #FDBA74;
    background: rgba(249, 115, 22, 0.16);
    border-color: #EA580C;
}

.priority-low {
    color: #93C5FD;
    background: rgba(59, 130, 246, 0.16);
    border-color: #2563EB;
}

/* SMOOTH ANIMATIONS */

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

div[data-testid="stVerticalBlockBorderWrapper"] {
    animation: fadeInUp 0.45s ease both;
}

div[data-testid="stMetric"] {
    animation: fadeInUp 0.5s ease both;
}

/* CHECKBOXES */

.stCheckbox label {
    color: #E2E8F0 !important;
}

/* PROGRESS BAR */

div[data-testid="stProgress"] > div {
    background-color: #334155;
    border-radius: 20px;
    height: 12px;
}

div[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, #2563EB, #22D3EE);
    border-radius: 20px;
}

/* ALERTS */

div[data-testid="stAlert"] {
    border-radius: 11px;
}

/* DIVIDERS */

hr {
    border-color: #344B6B !important;
}

/* FORMS */

div[data-testid="stForm"] {
    background-color: #172338;
    border: 1px solid #354D6D;
    border-radius: 14px;
    padding: 20px;
}

/* FOOTER */

footer {
    visibility: hidden;
}

/* GENERAL TRANSITIONS */

button,
input,
textarea {
    transition: all 0.2s ease;
}

</style>
""", unsafe_allow_html=True)


# ================================================
# ACTIVATE SMOKE ANIMATION
# ================================================

add_smoke_animation()


# ================================================
# INITIALIZE APPLICATION
# ================================================

initialize_db()


@st.cache_resource
def run_scheduler():
    start_scheduler()


run_scheduler()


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
        "final deadline", "submission",
        "assignment submission", "project submission",
        "project deadline", "job application deadline",
        "interview preparation", "client deadline"
    ]

    low_keywords = [
        "someday", "optional", "whenever",
        "no hurry", "not important", "if possible",
        "leisure", "hobby", "free time",
        "watch a movie", "play games"
    ]

    if any(keyword in text for keyword in high_keywords):
        return "High"

    elif any(keyword in text for keyword in low_keywords):
        return "Low"

    return "Medium"


# ================================================
# CREATE TASK PRIORITY CALLBACK
# ================================================

def update_create_priority():

    task_text = st.session_state.get("task_input", "")

    st.session_state["create_priority"] = suggest_priority(
        task_text
    )


# ================================================
# DATABASE HELPERS
# ================================================

def get_all_tasks():

    connection = get_connection()

    try:

        tasks = connection.execute("""
            SELECT *
            FROM tasks
            ORDER BY task_id DESC
        """).fetchall()

        return tasks

    finally:

        connection.close()


def get_display_status(task):
    return get_task_status(task)


def get_task_priority(task):
    return task["priority"] or "Medium"


# ================================================
# STATUS AND PRIORITY BADGES
# ================================================

def display_status_badge(status):

    badge_styles = {
        "Pending": ("status-pending", "🟡", "PENDING"),
        "Completed": ("status-completed", "🟢", "COMPLETED"),
        "Overdue": ("status-overdue", "🔴", "OVERDUE")
    }

    css_class, emoji, label = badge_styles.get(
        status,
        ("status-pending", "🟡", status.upper())
    )

    st.markdown(
        f'<span class="status-badge {css_class}">'
        f'{emoji} {label}'
        f'</span>',
        unsafe_allow_html=True
    )


def display_priority_badge(priority):

    badge_styles = {
        "High": ("priority-high", "🔴", "HIGH PRIORITY"),
        "Medium": ("priority-medium", "🟠", "MEDIUM PRIORITY"),
        "Low": ("priority-low", "🔵", "LOW PRIORITY")
    }

    css_class, emoji, label = badge_styles.get(
        priority,
        ("priority-medium", "🟠", "MEDIUM PRIORITY")
    )

    st.markdown(
        f'<span class="status-badge {css_class}">'
        f'{emoji} {label}'
        f'</span>',
        unsafe_allow_html=True
    )


# ================================================
# ANALYTICS BAR CHART
# ================================================

def display_bar_chart(title, categories, values):

    chart_data = [
        {
            "Category": category,
            "Tasks": int(value)
        }
        for category, value in zip(categories, values)
    ]

    maximum_value = max(values, default=0)

    chart_spec = {

        "data": {
            "values": chart_data
        },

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
                            "labelColor": "#E2E8F0",
                            "domainColor": "#64748B",
                            "tickColor": "#64748B"
                        }
                    },

                    "y": {
                        "field": "Tasks",
                        "type": "quantitative",

                        "scale": {
                            "domain": [
                                0,
                                max(1, maximum_value + 1)
                            ]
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

            "view": {
                "stroke": None
            },

            "axis": {
                "labelFontSize": 13,
                "titleFontSize": 13
            }
        }
    }

    st.subheader(title)

    st.vega_lite_chart(
        spec=chart_spec,
        use_container_width=True
    )


# ================================================
# APPLICATION HEADER
# ================================================

st.title("🚀 TaskPilot AI")

st.markdown(
    "### Your Personal AI-Powered Task Manager"
)

st.caption(
    "Organize your work  •  Manage deadlines  •  Improve productivity"
)

st.divider()


# ================================================
# SIDEBAR NAVIGATION
# ================================================

st.sidebar.title("🚀 TaskPilot AI")

st.sidebar.caption(
    "PERSONAL PRODUCTIVITY MANAGER"
)

st.sidebar.divider()

menu = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Create Task",
        "View Tasks"
    ]
)

st.sidebar.divider()

st.sidebar.markdown(
    "**Stay organized. Stay productive.**"
)

st.sidebar.caption(
    "Smart Task Management"
)


# ================================================
# DASHBOARD
# ================================================

if menu == "Dashboard":

    st.header("📊 Dashboard Overview")

    st.caption(
        "Your complete productivity overview."
    )

    tasks = get_all_tasks()

    total_tasks = len(tasks)

    pending_tasks = sum(
        1 for task in tasks
        if get_display_status(task) == "Pending"
    )

    completed_tasks = sum(
        1 for task in tasks
        if get_display_status(task) == "Completed"
    )

    overdue_tasks = sum(
        1 for task in tasks
        if get_display_status(task) == "Overdue"
    )

    high_priority = sum(
        1 for task in tasks
        if get_task_priority(task) == "High"
    )

    medium_priority = sum(
        1 for task in tasks
        if get_task_priority(task) == "Medium"
    )

    low_priority = sum(
        1 for task in tasks
        if get_task_priority(task) == "Low"
    )

    # MAIN STATISTICS

    st.subheader("📌 Task Statistics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tasks", total_tasks)
    col2.metric("Pending Tasks", pending_tasks)
    col3.metric("Completed Tasks", completed_tasks)
    col4.metric("Overdue Tasks", overdue_tasks)

    st.divider()

    # PRIORITY OVERVIEW

    st.subheader("🎯 Priority Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("🔴 High Priority", high_priority)
    col2.metric("🟡 Medium Priority", medium_priority)
    col3.metric("🟢 Low Priority", low_priority)

    st.divider()

    # ALL TASKS

    st.header("📋 All Tasks")

    st.caption(
        "Your complete list of tasks, deadlines and priorities."
    )

    if tasks:

        for task in tasks:

            task_status = get_display_status(task)
            task_priority = get_task_priority(task)

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.markdown(
                        f"**{task['title']}**"
                    )

                    st.caption(
                        f"📅 {task['due_date']}  |  "
                        f"🕒 {task['due_time']}"
                    )

                    display_priority_badge(task_priority)
                    display_status_badge(task_status)

                    if task["description"]:

                        st.caption(
                            task["description"]
                        )

    else:

        st.info(
            "No tasks available. Create your first task!"
        )

    st.divider()

    # PRODUCTIVITY ANALYTICS

    st.header("📈 Productivity Analytics")

    st.caption(
        "Understand your task distribution through visual analytics."
    )

    display_bar_chart(
        title="📊 Task Status Distribution",
        categories=["Completed", "Pending", "Overdue"],
        values=[
            completed_tasks,
            pending_tasks,
            overdue_tasks
        ]
    )

    st.divider()

    display_bar_chart(
        title="🎯 Priority Distribution",
        categories=["High", "Medium", "Low"],
        values=[
            high_priority,
            medium_priority,
            low_priority
        ]
    )

    st.divider()

    # TASK COMPLETION RATE

    st.header("🏆 Task Completion Rate")

    if total_tasks > 0:
        completion_rate = (
            completed_tasks / total_tasks
        ) * 100
    else:
        completion_rate = 0

    col1, col2 = st.columns([1, 2])

    with col1:

        st.metric(
            "Overall Completion Rate",
            f"{completion_rate:.1f}%"
        )

    with col2:

        st.progress(
            completion_rate / 100
        )

        st.caption(
            f"You have completed {completed_tasks} "
            f"out of {total_tasks} total tasks."
        )


# ================================================
# CREATE TASK
# ================================================

elif menu == "Create Task":

    st.header("➕ Create New Task")

    st.caption(
        "Describe your task naturally. TaskPilot AI will extract its details."
    )

    st.divider()

    if "create_priority" not in st.session_state:
        st.session_state["create_priority"] = "Medium"

    # NATURAL LANGUAGE INPUT

    user_input = st.text_input(
        "Describe your task",
        placeholder=(
            "Remind me to complete an urgent Java project tomorrow at 10 AM"
        ),
        key="task_input",
        on_change=update_create_priority
    )

    # PRIORITY SUGGESTION

    suggested_priority = suggest_priority(user_input)

    st.info(
        f"🤖 TaskPilot AI suggests: {suggested_priority} Priority"
    )

    selected_priority = st.selectbox(
        "Select Task Priority",
        ["High", "Medium", "Low"],
        key="create_priority"
    )

    st.caption(
        "You can manually change the suggested priority."
    )

    st.divider()

    # CREATE TASK BUTTON

    if st.button(
        "➕ Create Task",
        use_container_width=True
    ):

        if not user_input.strip():

            st.error(
                "Please enter a task description."
            )

        else:

            try:

                details = extract_task_details(user_input)

                add_task(
                    title=details["title"],
                    description=details["description"],
                    due_date=details["due_date"],
                    due_time=details["due_time"],
                    priority=selected_priority
                )

                st.success(
                    "Task created successfully!"
                )

                st.subheader("Created Task Details")

                st.write(f"**Task:** {details['title']}")
                st.write(f"**Date:** {details['due_date']}")
                st.write(f"**Time:** {details['due_time']}")
                st.write(f"**Priority:** {selected_priority}")

                display_priority_badge(selected_priority)

                st.balloons()

            except ValueError as error:

                st.error(str(error))


# ================================================
# VIEW TASKS
# ================================================

elif menu == "View Tasks":

    st.header("📋 Manage Your Tasks")

    st.caption(
        "Search, filter, edit, complete and delete your tasks."
    )

    tasks = get_all_tasks()

    if not tasks:

        st.info(
            "No tasks found. Create your first task!"
        )

    else:

        # SEARCH

        search_query = st.text_input(
            "🔍 Search Tasks",
            placeholder="Search by task title or description..."
        )

        # FILTERS AND SORTING

        col1, col2, col3 = st.columns(3)

        with col1:

            status_filter = st.selectbox(
                "Filter by Status",
                [
                    "All Tasks",
                    "Pending",
                    "Overdue",
                    "Completed"
                ]
            )

        with col2:

            priority_filter = st.selectbox(
                "Filter by Priority",
                [
                    "All Priorities",
                    "High",
                    "Medium",
                    "Low"
                ]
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

        # DATE FILTER

        filter_by_date = st.checkbox(
            "Filter by Due Date"
        )

        selected_date = None

        if filter_by_date:

            selected_date = st.date_input(
                "Select Due Date"
            )

        st.divider()

        # APPLY FILTERS

        filtered_tasks = []

        for task in tasks:

            task_status = get_display_status(task)
            task_priority = get_task_priority(task)

            if search_query.strip():

                search_text = search_query.lower()

                title = task["title"].lower()

                description = (
                    task["description"] or ""
                ).lower()

                if (
                    search_text not in title
                    and search_text not in description
                ):
                    continue

            if (
                status_filter != "All Tasks"
                and task_status != status_filter
            ):
                continue

            if (
                priority_filter != "All Priorities"
                and task_priority != priority_filter
            ):
                continue

            if filter_by_date:

                if task["due_date"] != selected_date.isoformat():
                    continue

            filtered_tasks.append(task)

        # SORTING

        priority_order = {
            "High": 1,
            "Medium": 2,
            "Low": 3
        }

        if sort_option == "Oldest First":

            filtered_tasks.sort(
                key=lambda task: task["task_id"]
            )

        elif sort_option == "High to Low Priority":

            filtered_tasks.sort(
                key=lambda task: (
                    priority_order.get(
                        get_task_priority(task),
                        2
                    ),
                    -task["task_id"]
                )
            )

        elif sort_option == "Low to High Priority":

            filtered_tasks.sort(
                key=lambda task: (
                    -priority_order.get(
                        get_task_priority(task),
                        2
                    ),
                    -task["task_id"]
                )
            )

        else:

            filtered_tasks.sort(
                key=lambda task: task["task_id"],
                reverse=True
            )

        # TASK COUNT

        st.write(
            f"**Showing {len(filtered_tasks)} "
            f"of {len(tasks)} tasks**"
        )

        # DISPLAY TASKS

        if not filtered_tasks:

            st.warning(
                "No matching tasks found."
            )

        else:

            for task in filtered_tasks:

                task_id = task["task_id"]

                task_status = get_display_status(task)
                task_priority = get_task_priority(task)

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.subheader(
                            task["title"]
                        )

                        st.write(
                            f"**Task ID:** {task_id}"
                        )

                        st.write(
                            f"**Due Date:** {task['due_date']}"
                        )

                        st.write(
                            f"**Due Time:** {task['due_time']}"
                        )

                        st.write(
                            f"**Description:** "
                            f"{task['description'] or 'No description'}"
                        )

                        display_priority_badge(task_priority)
                        display_status_badge(task_status)

                    with col2:

                        # COMPLETE

                        if task["status"] == "pending":

                            if st.button(
                                "✅ Complete",
                                key=f"complete_{task_id}",
                                use_container_width=True
                            ):

                                complete_task(task_id)

                                st.success(
                                    "Task completed!"
                                )

                                st.rerun()

                        # EDIT

                        if st.button(
                            "✏️ Edit",
                            key=f"edit_{task_id}",
                            use_container_width=True
                        ):

                            st.session_state[
                                "editing_task_id"
                            ] = task_id

                            st.rerun()

                        # DELETE

                        if st.button(
                            "🗑️ Delete",
                            key=f"delete_{task_id}",
                            use_container_width=True
                        ):

                            delete_task(task_id)

                            if (
                                st.session_state.get(
                                    "editing_task_id"
                                ) == task_id
                            ):

                                del st.session_state[
                                    "editing_task_id"
                                ]

                            st.success(
                                "Task deleted!"
                            )

                            st.rerun()

    # EDIT TASK FORM

    editing_task_id = st.session_state.get(
        "editing_task_id"
    )

    if editing_task_id is not None:

        task_to_edit = next(
            (
                task for task in tasks
                if task["task_id"] == editing_task_id
            ),
            None
        )

        if task_to_edit is not None:

            st.divider()

            st.header(
                f"✏️ Edit Task #{editing_task_id}"
            )

            with st.form("edit_task_form"):

                new_title = st.text_input(
                    "Task Title",
                    value=task_to_edit["title"]
                )

                new_description = st.text_area(
                    "Description",
                    value=task_to_edit["description"] or ""
                )

                new_date = st.date_input(
                    "Due Date",
                    value=date.fromisoformat(
                        task_to_edit["due_date"]
                    )
                )

                new_time = st.time_input(
                    "Due Time",
                    value=time.fromisoformat(
                        task_to_edit["due_time"]
                    )
                )

                edit_suggestion = suggest_priority(
                    task_to_edit["title"] + " " +
                    (task_to_edit["description"] or "")
                )

                current_priority = get_task_priority(
                    task_to_edit
                )

                st.info(
                    f"🤖 Suggested priority: {edit_suggestion}"
                )

                edit_priority = st.selectbox(
                    "Task Priority",
                    ["High", "Medium", "Low"],
                    index=[
                        "High",
                        "Medium",
                        "Low"
                    ].index(
                        current_priority
                        if current_priority in [
                            "High",
                            "Medium",
                            "Low"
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

            # SAVE CHANGES

            if save_changes:

                if not new_title.strip():

                    st.error(
                        "Task title cannot be empty."
                    )

                else:

                    update_task(
                        task_id=editing_task_id,
                        title=new_title.strip(),
                        description=new_description,
                        due_date=new_date.isoformat(),
                        due_time=new_time.strftime("%H:%M"),
                        priority=edit_priority
                    )

                    st.success(
                        "Task updated successfully!"
                    )

                    del st.session_state[
                        "editing_task_id"
                    ]

                    st.rerun()

            # CANCEL EDIT

            if cancel_edit:

                del st.session_state[
                    "editing_task_id"
                ]

                st.rerun()

        else:

            del st.session_state["editing_task_id"]


# ================================================
# APPLICATION FOOTER
# ================================================

st.divider()

st.caption(
    "🚀 TaskPilot AI  |  Smart Task Management & Productivity"
)

st.caption(
    "Built with Python and Streamlit"
)
