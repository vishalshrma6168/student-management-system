
import streamlit as st
import pdfplumber
import pandas as pd
import re
import io

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# =====================================
# 2. LOGIN SYSTEM
# =====================================

USERNAME = "admin"
PASSWORD = "admin123"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "results" not in st.session_state:
    st.session_state.results = None


def login_page():

    st.title("📄 AI Resume Analyzer")
    st.subheader("HR Login Portal")

    st.write("Welcome to Smart Recruitment System")

    username = st.text_input("Username")

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login", type="primary"):

        if username == USERNAME and password == PASSWORD:

            st.session_state.logged_in = True
            st.rerun()

        else:
            st.error("Invalid Username or Password")


# =====================================
# 3. JOB ROLES AND SKILLS
# =====================================

JOB_ROLES = {

    "HR Executive": [
        "Recruitment",
        "Communication",
        "Employee Relations",
        "Payroll",
        "Onboarding",
        "MS Excel"
    ],

    "Computer Engineer": [
        "C++",
        "Java",
        "Python",
        "Data Structures",
        "Operating Systems",
        "Computer Networks"
    ],

    "Python Developer": [
        "Python",
        "SQL",
        "Django",
        "Flask",
        "Git",
        "OOP"
    ],

    "Data Analyst": [
        "Python",
        "SQL",
        "Excel",
        "Power BI",
        "Pandas",
        "Statistics"
    ],

    "Web Developer": [
        "HTML",
        "CSS",
        "JavaScript",
        "React",
        "SQL"
    ]
}


# =====================================
# 4. PDF TEXT EXTRACTION
# =====================================

def extract_text(file):

    text = ""

    with pdfplumber.open(
        io.BytesIO(file.getvalue())
    ) as pdf:

        for page in pdf.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text


# =====================================
# 5. EMAIL EXTRACTION
# =====================================

def get_email(text):

    match = re.search(
        r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
        text
    )

    return match.group(0) if match else "Not Found"


# =====================================
# 6. PHONE EXTRACTION
# =====================================

def get_phone(text):

    match = re.search(
        r'(?<!\d)(?:\+91[-\s]?)?[6-9]\d{9}(?!\d)',
        text
    )

    return match.group(0) if match else "Not Found"


# =====================================
# 7. SKILL MATCHING
# =====================================

def analyze_skills(text, skills):

    text = text.lower()

    matched = []
    missing = []

    for skill in skills:

        pattern = (
            r'(?<![a-z0-9])'
            + re.escape(skill.lower())
            + r'(?![a-z0-9])'
        )

        if re.search(pattern, text):

            matched.append(skill)

        else:

            missing.append(skill)

    score = (
        round(len(matched) / len(skills) * 100, 2)
        if skills else 0
    )

    return matched, missing, score


# =====================================
# 8. EXCEL REPORT GENERATION
# =====================================

def create_excel_report(df):

    output = io.BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="All Candidates",
            index=False
        )

        shortlisted = df[
            df["Status"] == "Shortlisted"
        ]

        shortlisted.to_excel(
            writer,
            sheet_name="Shortlisted",
            index=False
        )

    output.seek(0)

    return output.getvalue()


# =====================================
# 9. MAIN DASHBOARD
# =====================================

def dashboard():

    st.title("📊 HR Recruitment Dashboard")

    st.success("Welcome to AI Resume Analyzer!")

    if st.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.results = None
        st.rerun()

    st.divider()

    # JOB ROLE

    st.subheader("1. Select Job Role")

    role = st.selectbox(
        "Choose Job Category",
        list(JOB_ROLES.keys())
    )

    # SKILLS

    st.subheader("2. Select Required Skills")

    selected_skills = st.multiselect(
        "Choose Required Skills",
        options=JOB_ROLES[role],
        default=JOB_ROLES[role]
    )

    # MATCH THRESHOLD

    threshold = st.slider(
        "Minimum Skill Match Percentage",
        0,
        100,
        60
    )

    st.divider()

    # RESUME UPLOAD

    st.subheader("3. Upload Multiple Resumes")

    uploaded_files = st.file_uploader(
        "Upload Candidate Resumes (PDF)",
        type=["pdf"],
        accept_multiple_files=True
    )

    # ANALYZE BUTTON

    if st.button(
        "Analyze Resumes",
        type="primary"
    ):

        if not uploaded_files:

            st.warning("Please upload resumes first.")

        elif not selected_skills:

            st.warning("Please select at least one skill.")

        else:

            results = []

            progress = st.progress(0)

            for index, file in enumerate(uploaded_files):

                try:

                    resume_text = extract_text(file)

                    if not resume_text.strip():

                        st.warning(
                            f"Could not read {file.name}"
                        )

                        continue

                    matched, missing, score = analyze_skills(
                        resume_text,
                        selected_skills
                    )

                    candidate_name = file.name.rsplit(
                        ".", 1
                    )[0]

                    status = (
                        "Shortlisted"
                        if score >= threshold
                        else "Needs Review"
                    )

                    results.append({

                        "Candidate Name": candidate_name,

                        "Email": get_email(resume_text),

                        "Phone": get_phone(resume_text),

                        "Job Role": role,

                        "Matched Skills": ", ".join(matched),

                        "Missing Skills": ", ".join(missing),

                        "Match Score": score,

                        "Status": status

                    })

                except Exception as error:

                    st.warning(
                        f"Error reading {file.name}: {error}"
                    )

                finally:

                    progress.progress(
                        (index + 1) / len(uploaded_files)
                    )

            st.session_state.results = results

            st.success("Resume Analysis Completed!")


    # =====================================
    # 10. RESULTS DASHBOARD
    # =====================================

    if st.session_state.results is not None:

        results = st.session_state.results

        if results:

            df = pd.DataFrame(results)

            df = df.sort_values(
                by="Match Score",
                ascending=False
            ).reset_index(drop=True)

            shortlisted = df[
                df["Status"] == "Shortlisted"
            ]

            st.divider()

            st.header("4. Candidate Analysis")

            # METRICS

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Resumes",
                len(df)
            )

            col2.metric(
                "Shortlisted",
                len(shortlisted)
            )

            col3.metric(
                "Needs Review",
                len(df) - len(shortlisted)
            )

            col4.metric(
                "Average Match",
                f"{df['Match Score'].mean():.2f}%"
            )

            # ALL CANDIDATES

            st.subheader("All Candidates")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            # SHORTLISTED

            st.subheader("Shortlisted Candidates")

            if not shortlisted.empty:

                st.dataframe(
                    shortlisted,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No candidates shortlisted.")

            # =====================================
            # 11. GRAPHICAL DASHBOARD
            # =====================================

            st.divider()

            st.header("5. Graphical Analytics Dashboard")

            # MATCH SCORE CHART

            st.subheader("Candidate Skill Matching")

            chart_data = df.set_index(
                "Candidate Name"
            )[["Match Score"]]

            st.bar_chart(chart_data)

            # STATUS CHART

            st.subheader("Candidate Selection Analysis")

            status_data = (
                df["Status"]
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Candidates")
            )

            st.bar_chart(
                status_data.set_index("Status")
            )

            # TOP CANDIDATE

            st.subheader("Top Matching Candidate")

            best_candidate = df.iloc[0]

            st.success(
                f"Candidate: {best_candidate['Candidate Name']}"
            )

            st.info(
                f"Match Score: {best_candidate['Match Score']}%"
            )

            # =====================================
            # 12. CANDIDATE FILTER
            # =====================================

            st.divider()

            st.header("6. Search Candidates")

            search_name = st.text_input(
                "Search Candidate by Name"
            )

            if search_name:

                filtered = df[
                    df["Candidate Name"].str.contains(
                        search_name,
                        case=False,
                        na=False
                    )
                ]

                st.dataframe(
                    filtered,
                    use_container_width=True,
                    hide_index=True
                )

            # =====================================
            # 13. DOWNLOAD CSV REPORT
            # =====================================

            st.divider()

            st.header("7. Download Reports")

            csv_data = df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "📥 Download CSV Report",
                data=csv_data,
                file_name="resume_analysis_report.csv",
                mime="text/csv"
            )

            # =====================================
            # 14. DOWNLOAD EXCEL REPORT
            # =====================================

            excel_data = create_excel_report(df)

            st.download_button(
                "📊 Download Excel Report",
                data=excel_data,
                file_name="resume_analysis_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        else:

            st.warning("No readable resumes found.")


# =====================================
# 15. RUN APPLICATION
# =====================================

if st.session_state.logged_in:

    dashboard()

else:

    login_page()
