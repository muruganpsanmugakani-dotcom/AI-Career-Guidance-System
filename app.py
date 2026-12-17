import streamlit as st
import sqlite3
import hashlib
import secrets
from pathlib import Path

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Career Guidance System",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# DATABASE
# ==========================================

DB_NAME = str(Path(__file__).resolve().parent / "users.db")


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS portfolio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            project_title TEXT NOT NULL,
            description TEXT,
            technologies TEXT,
            achievement TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()


def register_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    try:
        cursor.execute("""
            INSERT INTO users (username, salt, password_hash)
            VALUES (?, ?, ?)
        """, (username, salt, password_hash))

        conn.commit()
        result = True

    except sqlite3.IntegrityError:
        result = False

    conn.close()
    return result


def login_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT salt, password_hash
        FROM users
        WHERE username = ?
    """, (username,))

    user = cursor.fetchone()
    conn.close()

    if user is None:
        return False

    salt, saved_hash = user
    entered_hash = hash_password(password, salt)

    return secrets.compare_digest(saved_hash, entered_hash)


def save_portfolio(username, title, description, technologies, achievement):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO portfolio
        (username, project_title, description, technologies, achievement)
        VALUES (?, ?, ?, ?, ?)
    """, (username, title, description, technologies, achievement))

    conn.commit()
    conn.close()


def get_portfolio(username):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, project_title, description,
               technologies, achievement, created_at
        FROM portfolio
        WHERE username = ?
        ORDER BY id DESC
    """, (username,))

    records = cursor.fetchall()
    conn.close()
    return records


def delete_portfolio(item_id, username):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM portfolio
        WHERE id = ? AND username = ?
    """, (item_id, username))

    conn.commit()
    conn.close()


create_database()

# ==========================================
# CAREER DATA
# ==========================================

careers = {
    "AI Engineer": {
        "skills": ["Python Programming", "Machine Learning",
                   "Deep Learning", "Data Science", "Database Management"],
        "interests": ["Artificial Intelligence", "Data Science"],
        "description": "Develops intelligent systems using AI technologies.",
        "roadmap": ["Learn Python", "Study Mathematics",
                    "Learn Machine Learning", "Study Deep Learning",
                    "Build AI Projects"],
        "jobs": "AI Engineer, AI Developer, ML Engineer"
    },

    "Data Scientist": {
        "skills": ["Python Programming", "Data Science",
                   "Statistics", "Machine Learning", "Database Management"],
        "interests": ["Data Science", "Artificial Intelligence"],
        "description": "Analyzes data to discover useful patterns.",
        "roadmap": ["Learn Python", "Study Statistics",
                    "Learn SQL", "Practice Data Analysis",
                    "Learn Machine Learning"],
        "jobs": "Data Scientist, Data Analyst, Business Analyst"
    },

    "Machine Learning Engineer": {
        "skills": ["Python Programming", "Machine Learning",
                   "Deep Learning", "Data Science", "Database Management"],
        "interests": ["Machine Learning", "Artificial Intelligence"],
        "description": "Builds and improves machine learning models.",
        "roadmap": ["Learn Python", "Study Statistics",
                    "Learn ML Algorithms", "Learn Deep Learning",
                    "Build ML Projects"],
        "jobs": "ML Engineer, AI Developer"
    },

    "Cloud Engineer": {
        "skills": ["Python Programming", "JavaScript",
                   "Cloud Computing", "Networking", "Database Management"],
        "interests": ["Cloud Computing", "Web Development"],
        "description": "Manages cloud infrastructure and services.",
        "roadmap": ["Learn Networking", "Learn Linux",
                    "Study Cloud Basics", "Learn AWS or Azure",
                    "Build Cloud Projects"],
        "jobs": "Cloud Engineer, Cloud Administrator"
    },

    "Cybersecurity Analyst": {
        "skills": ["Python Programming", "Networking",
                   "Cybersecurity", "Linux"],
        "interests": ["Cybersecurity"],
        "description": "Helps protect computer systems and networks.",
        "roadmap": ["Learn Networking", "Learn Linux",
                    "Study Security Basics", "Understand Security Tools",
                    "Practice in Legal Learning Labs"],
        "jobs": "Security Analyst, SOC Analyst"
    },

    "Software Developer": {
        "skills": ["Python Programming", "JavaScript",
                   "Java", "Problem Solving"],
        "interests": ["Software Development", "Web Development"],
        "description": "Designs and develops software applications.",
        "roadmap": ["Learn Programming", "Study Data Structures",
                    "Practice Problem Solving", "Build Applications",
                    "Create a Portfolio"],
        "jobs": "Software Developer, Application Developer"
    },

    "Web Developer": {
        "skills": ["JavaScript", "HTML", "CSS", "Python Programming"],
        "interests": ["Web Development"],
        "description": "Creates websites and web applications.",
        "roadmap": ["Learn HTML", "Learn CSS",
                    "Learn JavaScript", "Study React",
                    "Build Websites"],
        "jobs": "Frontend Developer, Web Developer"
    },

    "App Developer": {
        "skills": ["Java", "Python Programming", "JavaScript"],
        "interests": ["App Development"],
        "description": "Develops applications for mobile devices.",
        "roadmap": ["Learn Java", "Study App Development",
                    "Understand UI Design", "Build Mobile Apps",
                    "Test Your Applications"],
        "jobs": "Android Developer, Mobile App Developer"
    },

    "DevOps Engineer": {
        "skills": ["Python Programming", "Cloud Computing",
                   "Linux", "Networking"],
        "interests": ["Cloud Computing"],
        "description": "Automates software development and deployment.",
        "roadmap": ["Learn Linux", "Learn Git",
                    "Study Docker", "Learn Cloud Platforms",
                    "Understand CI/CD"],
        "jobs": "DevOps Engineer, Site Reliability Engineer"
    },

    "Database Administrator": {
        "skills": ["SQL", "Python Programming", "Database Management"],
        "interests": ["Database Management"],
        "description": "Manages and maintains database systems.",
        "roadmap": ["Learn SQL", "Study Database Design",
                    "Learn Database Administration",
                    "Understand Backup and Security",
                    "Build Database Projects"],
        "jobs": "Database Administrator, SQL Developer"
    }
}

# ==========================================
# PROJECT IDEAS
# ==========================================

project_ideas = {
    "AI Engineer": [
        "AI Chatbot System",
        "Image Classification System"
    ],
    "Data Scientist": [
        "Student Performance Analysis",
        "Sales Data Analysis"
    ],
    "Machine Learning Engineer": [
        "House Price Prediction",
        "Movie Recommendation System"
    ],
    "Cloud Engineer": [
        "Cloud File Storage System"
    ],
    "Cybersecurity Analyst": [
        "Password Strength Checker"
    ],
    "Software Developer": [
        "Student Management System"
    ],
    "Web Developer": [
        "Personal Portfolio Website"
    ],
    "App Developer": [
        "Daily Task Manager App"
    ],
    "DevOps Engineer": [
        "Application Deployment Demo"
    ],
    "Database Administrator": [
        "Library Database Management System"
    ]
}

career_activities = {
    "AI Engineer": [
        "Understand a real-world problem",
        "Prepare and study data",
        "Develop an AI model",
        "Test model performance",
        "Improve the application"
    ],
    "Data Scientist": [
        "Collect data",
        "Clean datasets",
        "Analyze data patterns",
        "Create charts",
        "Prepare reports"
    ],
    "Machine Learning Engineer": [
        "Prepare training data",
        "Select an algorithm",
        "Train a model",
        "Test model performance",
        "Improve the model"
    ],
    "Cloud Engineer": [
        "Monitor cloud services",
        "Manage cloud resources",
        "Check application deployment",
        "Review performance",
        "Maintain cloud systems"
    ],
    "Cybersecurity Analyst": [
        "Review security alerts",
        "Monitor system activity",
        "Study security reports",
        "Identify possible risks",
        "Prepare recommendations"
    ],
    "Software Developer": [
        "Understand requirements",
        "Plan application features",
        "Write code",
        "Test the application",
        "Fix software issues"
    ],
    "Web Developer": [
        "Plan website design",
        "Create web pages",
        "Develop interactive features",
        "Test website functionality",
        "Improve user experience"
    ],
    "App Developer": [
        "Plan mobile app features",
        "Design app screens",
        "Write application code",
        "Test the app",
        "Improve user experience"
    ],
    "DevOps Engineer": [
        "Manage code repositories",
        "Automate software builds",
        "Configure deployment",
        "Monitor applications",
        "Support development teams"
    ],
    "Database Administrator": [
        "Monitor database performance",
        "Manage database access",
        "Maintain database records",
        "Plan backups",
        "Review database security"
    ]
}

# ==========================================
# RECOMMENDATION FUNCTIONS
# ==========================================

def calculate_score(career_name, selected_skills, selected_interest):
    details = careers[career_name]

    matched = [
        skill for skill in selected_skills
        if skill in details["skills"]
    ]

    skill_score = (
        len(matched) / len(selected_skills) * 60
        if selected_skills else 0
    )

    interest_score = (
        40 if selected_interest in details["interests"] else 0
    )

    return round(skill_score + interest_score, 1)


def get_recommendations(selected_skills, selected_interest):
    results = []

    for career_name in careers:
        score = calculate_score(
            career_name,
            selected_skills,
            selected_interest
        )

        matched = [
            skill for skill in selected_skills
            if skill in careers[career_name]["skills"]
        ]

        results.append({
            "career": career_name,
            "score": score,
            "matched": matched
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:3]


def get_skill_gap(career_name, student_skills):
    required = careers[career_name]["skills"]

    matched = [
        skill for skill in required
        if skill in student_skills
    ]

    missing = [
        skill for skill in required
        if skill not in student_skills
    ]

    readiness = (
        len(matched) / len(required) * 100
        if required else 0
    )

    return matched, missing, round(readiness, 1)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "logged_in": False,
    "username": "",
    "recommendations": [],
    "recommended_skills": [],
    "recommended_interest": "",
    "profile_saved": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #100d2c, #21164b, #30205e);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
div[data-testid="stMetric"] {
    background: #35265f;
    padding: 18px;
    border-radius: 12px;
}
div[data-testid="stForm"] {
    background: #241a49;
    padding: 20px;
    border-radius: 12px;
}
.stButton button {
    background: #8b5cf6;
    color: white;
    border-radius: 9px;
    border: none;
}
.stButton button:hover {
    background: #6d28d9;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# LOGIN AND REGISTER
# ==========================================

if not st.session_state.logged_in:

    st.title("🎓 AI-Based Career Guidance System")

    st.write(
        "Discover suitable career paths based on your skills and interests."
    )

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:

        st.subheader("Welcome Back")

        login_username = st.text_input(
            "Username",
            key="login_username"
        )

        login_password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            if login_user(login_username, login_password):
                st.session_state.logged_in = True
                st.session_state.username = login_username
                st.success("Login successful!")
                st.rerun()

            else:
                st.error("Invalid username or password.")

    with register_tab:

        st.subheader("Create Your Account")

        register_username = st.text_input(
            "Choose Username",
            key="register_username"
        )

        register_password = st.text_input(
            "Choose Password",
            type="password",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        if st.button("Create Account", use_container_width=True):

            if not register_username.strip() or not register_password:
                st.warning("Please fill in all fields.")

            elif register_password != confirm_password:
                st.error("Passwords do not match.")

            elif len(register_password) < 6:
                st.warning("Password must contain at least 6 characters.")

            elif register_user(
                register_username.strip(),
                register_password
            ):
                st.success("Account created! Please login.")

            else:
                st.error("Username already exists.")

# ==========================================
# MAIN APPLICATION
# ==========================================

else:

    st.sidebar.title("🎓 Career Guidance")

    st.sidebar.write(
        f"Welcome, {st.session_state.username}"
    )

    page = st.sidebar.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "👤 Student Profile",
            "🚀 Career Recommendations",
            "⚖️ Career Comparison",
            "🔮 What-If Career Explorer",
            "🎯 Skill Gap Analysis",
            "🗺️ Learning Roadmap",
            "🌟 Career Day Simulator",
            "💡 Project Idea Generator",
            "📁 My Portfolio"
        ]
    )

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.recommendations = []
        st.session_state.recommended_skills = []
        st.session_state.recommended_interest = ""
        st.rerun()

    # ======================================
    # DASHBOARD
    # ======================================

    if page == "🏠 Dashboard":

        st.title("🏠 Student Dashboard")

        st.write(
            "Welcome to your personalized career guidance platform."
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Career Options", len(careers))
        col2.metric("Main Modules", 9)
        col3.metric("Account", "Active")

        st.divider()

        st.subheader("✨ Explore Your Career Journey")

        st.write("""
        - Discover careers based on your skills and interests.
        - Compare suitable career options.
        - Explore skill gaps and learning roadmaps.
        - Simulate how learning a new skill changes a career match.
        - Explore daily activities in different career roles.
        - Generate career-based project ideas.
        - Build your personal project portfolio.
        """)

        st.info(
            "Start by opening Student Profile and entering your skills."
        )

    # ======================================
    # STUDENT PROFILE
    # ======================================

    elif page == "👤 Student Profile":

        st.title("👤 Student Profile")

        st.write(
            "Enter your details to receive career recommendations."
        )

        student_name = st.text_input(
            "Student Name",
            key="student_name"
        )

        education = st.selectbox(
            "Educational Qualification",
            [
                "B.E / B.Tech",
                "B.Sc",
                "BCA",
                "B.Com",
                "Diploma",
                "Other"
            ]
        )

        department = st.selectbox(
            "Department",
            [
                "Computer Science",
                "AI and Machine Learning",
                "Information Technology",
                "Electronics",
                "Other"
            ]
        )

        all_skills = [
            "Python Programming",
            "Java",
            "JavaScript",
            "HTML",
            "CSS",
            "Machine Learning",
            "Deep Learning",
            "Data Science",
            "Statistics",
            "Database Management",
            "SQL",
            "Networking",
            "Cybersecurity",
            "Linux",
            "Cloud Computing",
            "Problem Solving"
        ]

        selected_skills = st.multiselect(
            "Select Your Skills",
            all_skills
        )

        interests = [
            "Artificial Intelligence",
            "Data Science",
            "Machine Learning",
            "Cloud Computing",
            "Cybersecurity",
            "Software Development",
            "Web Development",
            "App Development",
            "Database Management"
        ]

        selected_interest = st.selectbox(
            "Select Your Career Interest",
            interests
        )

        if st.button("Save Profile and Get Recommendations"):

            if not student_name.strip():
                st.warning("Please enter your name.")

            elif not selected_skills:
                st.warning("Please select at least one skill.")

            else:
                st.session_state.recommended_skills = selected_skills
                st.session_state.recommended_interest = selected_interest

                st.session_state.recommendations = get_recommendations(
                    selected_skills,
                    selected_interest
                )

                st.session_state.profile_saved = True

                st.success("Profile saved successfully!")
                st.info(
                    "Open Career Recommendations to view your results."
                )

    # ======================================
    # CAREER RECOMMENDATIONS
    # ======================================

    elif page == "🚀 Career Recommendations":

        st.title("🚀 Top Career Recommendations")

        if not st.session_state.recommendations:

            st.warning("Please complete your Student Profile first.")

        else:

            for index, item in enumerate(
                st.session_state.recommendations,
                start=1
            ):

                career_name = item["career"]
                score = item["score"]

                with st.container(border=True):

                    st.subheader(
                        f"{index}. {career_name}"
                    )

                    st.metric("Career Match Score", f"{score}%")

                    st.progress(int(score))

                    st.write(
                        careers[career_name]["description"]
                    )

                    st.write(
                        "**Matched Skills:**",
                        ", ".join(item["matched"]) or "No matching skills"
                    )

                    st.write(
                        "**Possible Job Roles:**",
                        careers[career_name]["jobs"]
                    )

    # ======================================
    # CAREER COMPARISON
    # ======================================

    elif page == "⚖️ Career Comparison":

        st.title("⚖️ Career Comparison")

        if not st.session_state.recommendations:

            st.warning("Complete your Student Profile first.")

        else:

            available = [
                item["career"]
                for item in st.session_state.recommendations
            ]

            first = st.selectbox(
                "Select First Career",
                available,
                key="compare_first"
            )

            second = st.selectbox(
                "Select Second Career",
                available,
                index=min(1, len(available) - 1),
                key="compare_second"
            )

            if first == second:

                st.warning("Please select two different careers.")

            else:

                first_score = calculate_score(
                    first,
                    st.session_state.recommended_skills,
                    st.session_state.recommended_interest
                )

                second_score = calculate_score(
                    second,
                    st.session_state.recommended_skills,
                    st.session_state.recommended_interest
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.subheader(first)
                    st.metric("Match Score", f"{first_score}%")
                    st.write(careers[first]["description"])
                    st.write("**Skills:**", ", ".join(careers[first]["skills"]))
                    st.write("**Job Roles:**", careers[first]["jobs"])

                with col2:
                    st.subheader(second)
                    st.metric("Match Score", f"{second_score}%")
                    st.write(careers[second]["description"])
                    st.write("**Skills:**", ", ".join(careers[second]["skills"]))
                    st.write("**Job Roles:**", careers[second]["jobs"])

                if first_score > second_score:
                    st.success(f"{first} has the higher current match score.")

                elif second_score > first_score:
                    st.success(f"{second} has the higher current match score.")

                else:
                    st.info("Both careers have the same current match score.")

    # ======================================
    # WHAT-IF CAREER EXPLORER
    # ======================================

    elif page == "🔮 What-If Career Explorer":

        st.title("🔮 What-If Career Explorer")

        st.write(
            "Explore how learning an additional skill may change your career match score."
        )

        if not st.session_state.recommendations:

            st.warning("Complete your Student Profile first.")

        else:

            available = [
                item["career"]
                for item in st.session_state.recommendations
            ]

            selected_career = st.selectbox(
                "Choose a Career",
                available,
                key="whatif_career"
            )

            current_skills = st.session_state.recommended_skills

            current_score = calculate_score(
                selected_career,
                current_skills,
                st.session_state.recommended_interest
            )

            matched, missing, readiness = get_skill_gap(
                selected_career,
                current_skills
            )

            st.metric("Current Match Score", f"{current_score}%")

            if missing:

                new_skill = st.selectbox(
                    "What skill would you like to learn?",
                    missing,
                    key="whatif_skill"
                )

                simulated_skills = current_skills + [new_skill]

                simulated_score = calculate_score(
                    selected_career,
                    simulated_skills,
                    st.session_state.recommended_interest
                )

                difference = round(
                    simulated_score - current_score,
                    1
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Current Score",
                    f"{current_score}%"
                )

                col2.metric(
                    "Simulated Score",
                    f"{simulated_score}%",
                    delta=f"{difference} percentage points"
                )

                st.progress(int(simulated_score))

                st.success(
                    f"After adding {new_skill}, the estimated match score "
                    f"changes from {current_score}% to {simulated_score}%."
                )

                st.info(
                    "This is a simulation only. Your saved profile is not changed."
                )

            else:

                st.success(
                    "You have already selected all listed skills for this career."
                )

            st.caption(
                "The score is an educational estimate based on the existing "
                "rule-based recommendation formula. It does not predict career success."
            )

    # ======================================
    # SKILL GAP ANALYSIS
    # ======================================

    elif page == "🎯 Skill Gap Analysis":

        st.title("🎯 Skill Gap Analysis")

        if not st.session_state.recommendations:

            st.warning("Complete your Student Profile first.")

        else:

            available = [
                item["career"]
                for item in st.session_state.recommendations
            ]

            selected_career = st.selectbox(
                "Choose Career",
                available,
                key="gap_career"
            )

            matched, missing, readiness = get_skill_gap(
                selected_career,
                st.session_state.recommended_skills
            )

            col1, col2 = st.columns(2)

            with col1:

                st.subheader("✅ Matched Skills")

                if matched:
                    for skill in matched:
                        st.write("✔️", skill)
                else:
                    st.write("No matching skills yet.")

            with col2:

                st.subheader("📚 Skills to Learn")

                if missing:
                    for skill in missing:
                        st.write("📌", skill)
                else:
                    st.success("All listed skills are matched!")

            st.divider()

            st.metric("Skill Readiness", f"{readiness}%")
            st.progress(int(readiness))

            st.caption(
                "Readiness indicates the proportion of listed career skills "
                "that match your selected skills."
            )

    # ======================================
    # LEARNING ROADMAP
    # ======================================

    elif page == "🗺️ Learning Roadmap":

        st.title("🗺️ Personalized Learning Roadmap")

        if not st.session_state.recommendations:

            st.warning("Complete your Student Profile first.")

        else:

            available = [
                item["career"]
                for item in st.session_state.recommendations
            ]

            selected_career = st.selectbox(
                "Choose Career",
                available,
                key="roadmap_career"
            )

            details = careers[selected_career]

            st.subheader(f"Your Roadmap: {selected_career}")

            for number, step in enumerate(
                details["roadmap"],
                start=1
            ):

                with st.container(border=True):
                    st.subheader(f"Step {number}")
                    st.write(step)

            matched, missing, readiness = get_skill_gap(
                selected_career,
                st.session_state.recommended_skills
            )

            st.subheader("Skills to Focus On")

            if missing:
                for skill in missing:
                    st.checkbox(
                        f"Learn {skill}",
                        key=f"roadmap_{selected_career}_{skill}"
                    )
            else:
                st.success("You have selected all listed skills.")

            st.subheader("Career Opportunities")
            st.write(details["jobs"])

    # ======================================
    # CAREER DAY SIMULATOR
    # ======================================

    elif page == "🌟 Career Day Simulator":

        st.title("🌟 Career Day Simulator")

        st.write(
            "Explore typical activities in different technology careers."
        )

        selected_career = st.selectbox(
            "Choose a Career",
            list(career_activities.keys()),
            key="day_career"
        )

        st.subheader(f"A Day as a {selected_career}")

        st.info(careers[selected_career]["description"])

        st.write("### Typical Daily Activities")

        for number, activity in enumerate(
            career_activities[selected_career],
            start=1
        ):
            st.write(f"{number}. {activity}")

        st.write("### Common Tools")

        tool_list = {
            "AI Engineer": "Python, TensorFlow, PyTorch",
            "Data Scientist": "Python, SQL, Pandas, Power BI",
            "Machine Learning Engineer": "Python, Scikit-learn, TensorFlow",
            "Cloud Engineer": "AWS, Azure, Linux",
            "Cybersecurity Analyst": "Linux, Networking, Security Tools",
            "Software Developer": "Python, Java, Git, VS Code",
            "Web Developer": "HTML, CSS, JavaScript, React",
            "App Developer": "Java, Kotlin, Flutter",
            "DevOps Engineer": "Git, Docker, Linux, CI/CD",
            "Database Administrator": "SQL, MySQL, SQLite"
        }

        st.success(tool_list[selected_career])

        st.caption(
            "This is an educational example. Actual work varies by organization and role."
        )

    # ======================================
    # PROJECT IDEA GENERATOR
    # ======================================

    elif page == "💡 Project Idea Generator":

        st.title("💡 Career-Based Project Idea Generator")

        selected_career = st.selectbox(
            "Select a Career",
            list(project_ideas.keys()),
            key="project_career"
        )

        selected_project = st.selectbox(
            "Choose a Project Idea",
            project_ideas[selected_career],
            key="project_idea"
        )

        project_details = {
            "AI Chatbot System": (
                "Build a chatbot that answers common user questions.",
                "Python, Streamlit",
                "User Interface, Chatbot Logic, Response Display"
            ),
            "Image Classification System": (
                "Create a system that identifies image categories.",
                "Python, TensorFlow",
                "Image Upload, Model Prediction, Result Display"
            ),
            "Student Performance Analysis": (
                "Analyze student academic information.",
                "Python, Pandas, Matplotlib",
                "Data Upload, Data Cleaning, Visualization"
            ),
            "Sales Data Analysis": (
                "Analyze sales information and prepare reports.",
                "Python, Pandas, Power BI",
                "Dataset, Analysis, Dashboard"
            ),
            "House Price Prediction": (
                "Estimate house prices using sample data.",
                "Python, Scikit-learn",
                "Dataset, Model Training, Prediction"
            ),
            "Movie Recommendation System": (
                "Suggest movies based on user preferences.",
                "Python, Pandas",
                "User Preferences, Recommendation Logic, Results"
            ),
            "Cloud File Storage System": (
                "Build an application for organizing files.",
                "Python, Cloud Storage",
                "File Upload, Storage, File Management"
            ),
            "Password Strength Checker": (
                "Create a tool that explains password strength.",
                "Python, Streamlit",
                "Password Input, Strength Analysis, Suggestions"
            ),
            "Student Management System": (
                "Manage student records digitally.",
                "Python, SQLite, Streamlit",
                "Registration, Records, Search"
            ),
            "Personal Portfolio Website": (
                "Create a website to display skills and projects.",
                "HTML, CSS, JavaScript",
                "Home, About, Skills, Projects, Contact"
            ),
            "Daily Task Manager App": (
                "Create an application to organize daily tasks.",
                "Java, Android Studio",
                "Add Tasks, Edit Tasks, Task Status"
            ),
            "Application Deployment Demo": (
                "Understand a basic software deployment workflow.",
                "Git, Docker",
                "Source Code, Build, Deployment"
            ),
            "Library Database Management System": (
                "Manage books and member records.",
                "SQL, SQLite",
                "Books, Members, Issue Records"
            )
        }

        description, technologies, modules = project_details[selected_project]

        with st.container(border=True):

            st.subheader(selected_project)

            st.write("**Description**")
            st.write(description)

            st.write("**Suggested Modules**")
            st.write(modules)

            st.write("**Technologies**")
            st.write(technologies)

        st.caption(
            "These are educational project suggestions."
        )

    # ======================================
    # STUDENT PORTFOLIO
    # ======================================

    elif page == "📁 My Portfolio":

        st.title("📁 Student Portfolio Builder")

        username = st.session_state.username

        st.write(
            "Save your projects and learning achievements in your portfolio."
        )

        with st.form("portfolio_form"):

            project_title = st.text_input("Project Title")

            description = st.text_area(
                "Project Description"
            )

            technologies = st.text_input(
                "Technologies Used",
                placeholder="Python, Streamlit, SQLite"
            )

            achievement = st.text_input(
                "Achievement or Learning Outcome"
            )

            submit = st.form_submit_button("Save Project")

            if submit:

                if not project_title.strip():

                    st.warning("Please enter a project title.")

                else:

                    save_portfolio(
                        username,
                        project_title.strip(),
                        description.strip(),
                        technologies.strip(),
                        achievement.strip()
                    )

                    st.success("Project saved successfully!")
                    st.rerun()

        st.divider()

        st.subheader("🎓 My Saved Projects")

        records = get_portfolio(username)

        if records:

            st.metric("Total Projects", len(records))

            for record in records:

                item_id, title, desc, tech, achievement_text, created = record

                with st.container(border=True):

                    st.subheader(title)

                    st.write("**Description:**", desc or "Not provided")
                    st.write("**Technologies:**", tech or "Not provided")
                    st.write("**Achievement:**", achievement_text or "Not provided")

                    st.caption(f"Created: {created}")

                    if st.button(
                        "Delete Project",
                        key=f"delete_{item_id}"
                    ):

                        delete_portfolio(item_id, username)
                        st.success("Project deleted.")
                        st.rerun()

        else:

            st.info("Your portfolio is empty. Add your first project!")

    # ======================================
    # FOOTER
    # ======================================

    st.divider()

    st.caption(
        "🎓 AI-Based Career Guidance System | Educational Mini Project"
    )

    st.caption(
        "Recommendation method: Rule-Based Weighted Scoring."
    )