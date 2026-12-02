import json
from pathlib import Path
from datetime import date, datetime, timedelta
import streamlit as st

st.set_page_config(page_title="My Study Manager", page_icon="📚", layout="wide")

DATA_FILE = Path(__file__).with_name("study_data.json")
DEFAULT_SUBJECTS = [
    "Programming 1", "Physics", "Math", "English",
    "Computational Thinking", "Statistics"
]

def load_data():
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            data.setdefault("subjects", DEFAULT_SUBJECTS.copy())
            data.setdefault("tasks", [])
            data.setdefault("exams", [])
            data.setdefault("daily_hours", 4)
            data.setdefault("exam_period_start", "2026-12-20")
            return data
        except (json.JSONDecodeError, OSError):
            st.warning("Saved data could not be read. A fresh workspace was opened.")
    return {
        "subjects": DEFAULT_SUBJECTS.copy(),
        "tasks": [],
        "exams": [],
        "daily_hours": 4,
        "exam_period_start": "2026-12-20"
    }

def save_data():
    DATA_FILE.write_text(json.dumps(st.session_state.data, ensure_ascii=False, indent=2), encoding="utf-8")

if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

st.markdown("""
<style>
.block-container {padding-top: 1.7rem; padding-bottom: 3rem; max-width: 1200px;}
[data-testid="stSidebar"] {border-right: 1px solid rgba(120,120,120,.18);}
.hero {padding: 1.35rem 1.5rem; border-radius: 18px; background: linear-gradient(120deg,#172554,#1d4ed8); color:white; margin-bottom:1rem;}
.hero h1 {color:white; margin:0; font-size:2rem;}
.hero p {color:#dbeafe; margin:.35rem 0 0 0;}
.small-muted {color: #64748b; font-size:.9rem;}
.metric-card {padding:1rem; border:1px solid rgba(120,120,120,.22); border-radius:14px;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 📚 My Study Manager")
    st.caption("Your personal study workspace")
    page = st.radio(
        "Navigation",
        ["Dashboard", "My Subjects", "Study Tasks", "Exams", "Study Planner", "Settings"],
        label_visibility="collapsed"
    )
    st.divider()
    st.caption("Your data is saved locally on this laptop.")

def parse_day(value):
    try:
        return date.fromisoformat(value)
    except Exception:
        return None

def remaining_days(d):
    return (d - date.today()).days if d else None

if page == "Dashboard":
    st.markdown('<div class="hero"><h1>Good study day ✨</h1><p>A clear place to plan, focus, and track your progress.</p></div>', unsafe_allow_html=True)
    total = len(data["tasks"])
    done = sum(1 for t in data["tasks"] if t.get("done"))
    pending = total - done
    exam_start = parse_day(data.get("exam_period_start", "2026-12-20"))
    countdown = remaining_days(exam_start)
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Subjects", len(data["subjects"]))
    c2.metric("Study tasks", total)
    c3.metric("Completed", done)
    c4.metric("Days to exam period", countdown if countdown is not None else "—")
    st.subheader("Your subjects")
    cols = st.columns(3)
    for i, subject in enumerate(data["subjects"]):
        with cols[i % 3]:
            st.markdown(f'<div class="metric-card"><strong>📘 {subject}</strong><br><span class="small-muted">Your study subject</span></div>', unsafe_allow_html=True)
    st.subheader("Upcoming study tasks")
    upcoming = [t for t in data["tasks"] if not t.get("done")]
    upcoming.sort(key=lambda x: (x.get("planned_date") or "9999-12-31", x.get("deadline") or "9999-12-31"))
    if upcoming:
        for t in upcoming[:5]:
            due = t.get("deadline") or "No deadline"
            planned = t.get("planned_date") or "Not scheduled"
            st.write(f"**{t['title']}** · {t['subject']}  —  Study: {planned} · Due: {due}")
    else:
        st.info("No pending study tasks yet. Add your first topic in Study Tasks.")
    st.caption("Tip: Start by adding the chapters and lectures you need to study.")

elif page == "My Subjects":
    st.title("My Subjects")
    st.write("Your six subjects are already added. You can add more or remove subjects you no longer need.")
    for subject in list(data["subjects"]):
        col1, col2 = st.columns([5,1])
        col1.write(f"📘 **{subject}**")
        if col2.button("Remove", key=f"remove_{subject}"):
            data["subjects"].remove(subject)
            data["tasks"] = [t for t in data["tasks"] if t["subject"] != subject]
            save_data()
            st.rerun()
    st.divider()
    with st.form("add_subject_form"):
        new_subject = st.text_input("New subject name")
        submitted = st.form_submit_button("Add subject")
        if submitted:
            name = new_subject.strip()
            if not name:
                st.error("Subject name is required.")
            elif name in data["subjects"]:
                st.warning("This subject already exists.")
            else:
                data["subjects"].append(name)
                save_data()
                st.success("Subject added.")
                st.rerun()

elif page == "Study Tasks":
    st.title("Study Tasks")
    st.write("Add a lecture, chapter, assignment, revision session, or practice set.")
    if not data["subjects"]:
        st.warning("Add a subject first in My Subjects.")
    else:
        with st.form("new_task_form", clear_on_submit=True):
            title = st.text_input("Topic / task name *", placeholder="Example: Physics — Lecture 3")
            subject = st.selectbox("Subject", data["subjects"])
            kind = st.selectbox("Type", ["Lecture", "Chapter", "Revision", "Assignment", "Practice", "Other"])
            col1, col2 = st.columns(2)
            deadline = col1.date_input("Deadline (optional)", value=None)
            planned = col2.date_input("Planned study date (optional)", value=None)
            priority = st.select_slider("Priority", options=["Low", "Medium", "High"], value="Medium")
            submitted = st.form_submit_button("Add study task", type="primary")
            if submitted:
                if not title.strip():
                    st.error("Please enter a task name.")
                else:
                    data["tasks"].append({
                        "id": max([t["id"] for t in data["tasks"]], default=0) + 1,
                        "title": title.strip(), "subject": subject, "kind": kind,
                        "deadline": deadline.isoformat() if deadline else "",
                        "planned_date": planned.isoformat() if planned else "",
                        "priority": priority, "done": False
                    })
                    save_data()
                    st.success("Study task added and saved.")
                    st.rerun()
    st.divider()
    st.subheader("All study tasks")
    if not data["tasks"]:
        st.info("No tasks yet.")
    for task in data["tasks"]:
        with st.container(border=True):
            a,b,c = st.columns([4,2,1])
            a.markdown(f"**{task['title']}**")
            a.caption(f"{task['subject']} · {task.get('kind','Other')} · {task.get('priority','Medium')} priority")
            b.write("✅ Completed" if task.get("done") else "🕒 Pending")
            b.caption(f"Planned: {task.get('planned_date') or '—'}")
            if c.button("Delete", key=f"delete_{task['id']}"):
                st.session_state[f"confirm_delete_{task['id']}"] = True
            if st.session_state.get(f"confirm_delete_{task['id']}", False):
                st.warning(f"Delete '{task['title']}'?")
                y,n = st.columns(2)
                if y.button("Yes, delete", key=f"yes_{task['id']}"):
                    data["tasks"] = [x for x in data["tasks"] if x["id"] != task["id"]]
                    save_data()
                    st.rerun()
                if n.button("Cancel", key=f"no_{task['id']}"):
                    st.session_state[f"confirm_delete_{task['id']}"] = False
                    st.rerun()
            if not task.get("done"):
                if b.button("Mark complete", key=f"complete_{task['id']}"):
                    task["done"] = True
                    save_data()
                    st.rerun()
            else:
                if b.button("Reopen", key=f"reopen_{task['id']}"):
                    task["done"] = False
                    save_data()
                    st.rerun()

elif page == "Exams":
    st.title("Exams")
    st.write("The exam period is expected to start on 20 December 2026. Add each subject's exact exam date when you know it.")
    with st.form("exam_period_form"):
        start_default = parse_day(data.get("exam_period_start", "2026-12-20")) or date(2026,12,20)
        period_start = st.date_input("First exam date (estimated)", value=start_default)
        if st.form_submit_button("Save exam period"):
            data["exam_period_start"] = period_start.isoformat()
            save_data()
            st.success("Exam period saved.")
    st.divider()
    if data["subjects"]:
        with st.form("exam_form", clear_on_submit=True):
            exam_subject = st.selectbox("Subject", data["subjects"])
            exam_date = st.date_input("Exact exam date")
            notes = st.text_input("Notes (optional)", placeholder="Chapters included, room, etc.")
            if st.form_submit_button("Add exam"):
                data["exams"] = [e for e in data["exams"] if e["subject"] != exam_subject]
                data["exams"].append({"subject": exam_subject, "date": exam_date.isoformat(), "notes": notes.strip()})
                save_data()
                st.success("Exam date saved.")
                st.rerun()
    st.subheader("Exam schedule")
    if not data["exams"]:
        st.info("No exact subject exam dates entered yet.")
    for exam in sorted(data["exams"], key=lambda e:e["date"]):
        d = parse_day(exam["date"])
        left,right = st.columns([4,1])
        left.write(f"**{exam['subject']}** — {d.strftime('%A, %d %B %Y') if d else exam['date']}")
        left.caption(exam.get("notes") or "No notes")
        right.metric("Days left", remaining_days(d) if d else "—")

elif page == "Study Planner":
    st.title("Study Planner")
    st.write("Plan each task for a day. The dashboard will show your upcoming planned work.")
    tasks = [t for t in data["tasks"] if not t.get("done")]
    if not tasks:
        st.info("Add pending topics first in Study Tasks.")
    else:
        task_options = {f"{t['title']} ({t['subject']}) [ID {t['id']}]": t for t in tasks}
        selected_label = st.selectbox("Choose a task to schedule", list(task_options.keys()))
        planned_date = st.date_input("Study date", value=date.today())
        if st.button("Add to study day", type="primary"):
            task_options[selected_label]["planned_date"] = planned_date.isoformat()
            save_data()
            st.success("Task scheduled.")
            st.rerun()
        st.divider()
        st.subheader("Planned tasks")
        for t in sorted(tasks, key=lambda x:x.get("planned_date") or "9999-12-31"):
            st.write(f"**{t['planned_date'] or 'Unscheduled'}** · {t['title']} — {t['subject']}")

elif page == "Settings":
    st.title("Settings")
    st.write("Adjust your study preferences.")
    with st.form("settings_form"):
        hours = st.slider("Available study hours per day", 1, 10, int(data.get("daily_hours",4)))
        if st.form_submit_button("Save settings"):
            data["daily_hours"] = hours
            save_data()
            st.success("Settings saved.")
    st.divider()
    st.subheader("Your local data")
    st.caption(f"Data file: {DATA_FILE.name}")
    st.write("Your subjects, tasks, and exam dates are stored in study_data.json in this project folder.")
    if st.button("Restore default six subjects"):
        data["subjects"] = DEFAULT_SUBJECTS.copy()
        save_data()
        st.success("Default subjects restored.")
