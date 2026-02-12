import streamlit as st
import cv2
import os
import pandas as pd
from datetime import datetime
import time

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Secure Online Examination Portal",
    page_icon="🎓",
    layout="wide"
)

# ---------------- UI STYLE (DARK GREEN THEME) ----------------
st.markdown("""
<style>
body {
    background-color: #f0fdf4;
}
.main {
    padding: 1.5rem;
}
h1, h2, h3 {
    color: #064e3b;
}
.card {
    background-color: white;
    padding: 22px;
    border-radius: 14px;
    box-shadow: 0 6px 15px rgba(0,0,0,0.1);
    margin-bottom: 18px;
}
.stButton>button {
    background-color: #065f46;
    color: white;
    border-radius: 8px;
    height: 45px;
    width: 100%;
    font-size: 16px;
}
.stButton>button:hover {
    background-color: #064e3b;
}
.admin-btn {
    position: fixed;
    top: 20px;
    right: 30px;
    z-index: 999;
}
</style>
""", unsafe_allow_html=True)

# ---------------- FOLDERS ----------------
os.makedirs("data", exist_ok=True)
os.makedirs("cheating_images", exist_ok=True)

DATA_FILE = "data/students.csv"
if not os.path.exists(DATA_FILE):
    pd.DataFrame(
        columns=["Name", "RegNo", "Email", "Dept", "Status", "Proof"]
    ).to_csv(DATA_FILE, index=False)

# ---------------- FACE CASCADE ----------------
cascade_path = "haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(cascade_path)
if face_cascade.empty():
    st.error("❌ Haarcascade file missing")
    st.stop()

# ---------------- ADMIN ----------------
ADMIN_USER = "admin"
ADMIN_PASS = "admin123"

# ---------------- SESSION ----------------
if "page" not in st.session_state:
    st.session_state.page = "home"
if "student" not in st.session_state:
    st.session_state.student = {}
if "cheated" not in st.session_state:
    st.session_state.cheated = False
if "proofs" not in st.session_state:
    st.session_state.proofs = []
if "last_capture" not in st.session_state:
    st.session_state.last_capture = 0

# ================= HOME =================
if st.session_state.page == "home":

    # Admin login top-right
    st.markdown('<div class="admin-btn">', unsafe_allow_html=True)
    if st.button("🔐 Admin Login"):
        st.session_state.page = "admin_login"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <h1>🎓 Secure Online Examination Portal</h1>
        <p style="font-size:17px;">
        AI based proctored online exam system with real-time webcam monitoring and cheating detection.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        if st.button("🧑‍🎓 Student Login"):
            st.session_state.page = "student_login"
            st.rerun()

# ================= STUDENT LOGIN =================
elif st.session_state.page == "student_login":
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🧑‍🎓 Student Details")

    name = st.text_input("Name")
    regno = st.text_input("Register Number")
    email = st.text_input("Email")
    dept = st.text_input("Department")

    if st.button("▶ Start Exam"):
        if name and regno:
            st.session_state.student = {
                "Name": name,
                "RegNo": regno,
                "Email": email,
                "Dept": dept
            }
            st.session_state.page = "exam"
            st.rerun()
        else:
            st.error("Name & Register Number required")
    st.markdown("</div>", unsafe_allow_html=True)

# ================= EXAM =================
elif st.session_state.page == "exam":
    st.markdown("""
    <div class="card">
        <h2>📝 Python Online Examination</h2>
        <ul>
            <li>Camera is monitored automatically</li>
            <li>No multiple persons allowed</li>
            <li>Do not move away from camera</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])

    with col1:
        st.radio("1. Keyword to define function?", ["func", "def", "define", "method"])
        st.radio("2. Mutable datatype?", ["tuple", "list", "string", "int"])
        st.radio("3. Python file extension?", [".py", ".exe", ".pt", ".pyt"])
        st.radio("4. Used for exception handling?", ["try", "catch", "error", "handle"])
        st.radio("5. len([1,2,3])?", ["1", "2", "3", "4"])
        st.radio("6. Loop for sequence?", ["for", "do", "repeat", "switch"])
        st.radio("7. Python is?", ["Compiled", "Interpreted", "Binary", "None"])
        st.radio("8. Comment symbol?", ["#", "//", "--", "/*"])
        st.radio("9. Dictionary brackets?", ["{}", "()", "[]", "<>"])
        st.radio("10. Import keyword?", ["import", "include", "require", "using"])

    with col2:
        st.markdown("""
        <div class="card">
            <h3>🎥 Live Proctoring</h3>
            <p style="color:#065f46;">Camera Active</p>
        </div>
        """, unsafe_allow_html=True)

        frame_box = st.empty()

        cam = cv2.VideoCapture(0)
        ret, frame = cam.read()
        cam.release()

        if ret:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(
                gray, 1.1, 3, minSize=(80, 80)
            )

            reason = None
            if len(faces) == 0:
                reason = "Face Not Visible"
            elif len(faces) > 1:
                reason = "Multiple Faces"

            if reason and time.time() - st.session_state.last_capture > 5:
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                img = f"cheating_images/{st.session_state.student['RegNo']}_{ts}.jpg"
                cv2.imwrite(img, frame)
                st.session_state.cheated = True
                st.session_state.proofs.append(img)
                st.session_state.last_capture = time.time()
                st.error(f"⚠ Cheating Detected: {reason}")

            frame_box.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    if st.button("📤 Submit Exam"):
        status = "CHEATED" if st.session_state.cheated else "CLEAN"
        df = pd.read_csv(DATA_FILE)
        df.loc[len(df)] = [
            st.session_state.student["Name"],
            st.session_state.student["RegNo"],
            st.session_state.student["Email"],
            st.session_state.student["Dept"],
            status,
            ",".join(st.session_state.proofs)
        ]
        df.to_csv(DATA_FILE, index=False)

        st.success("✅ Exam Submitted Successfully")
        st.session_state.page = "home"
        st.session_state.cheated = False
        st.session_state.proofs = []
        st.rerun()

# ================= ADMIN LOGIN =================
elif st.session_state.page == "admin_login":
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🔐 Admin Login")

    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        if user == ADMIN_USER and pwd == ADMIN_PASS:
            st.session_state.page = "admin_panel"
            st.rerun()
        else:
            st.error("Invalid credentials")
    st.markdown("</div>", unsafe_allow_html=True)

# ================= ADMIN PANEL =================
elif st.session_state.page == "admin_panel":
    st.markdown("""
    <div class="card">
        <h2>📊 Administrator Dashboard</h2>
        <p>Student exam records and cheating evidence</p>
    </div>
    """, unsafe_allow_html=True)

    df = pd.read_csv(DATA_FILE)
    st.dataframe(df, use_container_width=True)

    st.subheader("🚨 Cheating Evidence")
    for _, row in df.iterrows():
        if row["Status"] == "CHEATED":
            st.markdown(f"**👤 {row['Name']} ({row['RegNo']})**")
            for img in str(row["Proof"]).split(","):
                if os.path.exists(img):
                    st.image(img, width=300)

    if st.button("Logout"):
        st.session_state.page = "home"
        st.rerun()  