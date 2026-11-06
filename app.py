
import streamlit as st
import os
import json
import hashlib
from datetime import datetime
import re


from clinical_agent import ClinicalAgent


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Clinical Assistant",
    page_icon="🏥",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "transcript": "",
    "clinical_result": None,
    "approved_result": None,
    "file_hash": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

os.makedirs("uploads", exist_ok=True)


# ==========================================
# CACHED AI AGENT
# ==========================================

@st.cache_resource(show_spinner=False)
def get_agent(model_name):
    return ClinicalAgent(model=model_name)


# ==========================================
# SAVE UPLOADED FILE
# ==========================================

def save_uploaded_file(uploaded_file):

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(
        file_bytes
    ).hexdigest()

    extension = os.path.splitext(
        uploaded_file.name
    )[1]

    file_path = os.path.join(
        "uploads",
        file_hash + extension
    )

    if not os.path.exists(file_path):

        with open(file_path, "wb") as f:
            f.write(file_bytes)

    return file_path, file_hash


# ==========================================
# APPROVED RECORDS HISTORY
# ==========================================

st.divider()

st.header("📂 Approved Clinical Records")
APPROVED_FOLDER = "APPROVED_FOLDER"

if os.path.exists(APPROVED_FOLDER):

    files = sorted(
        [
            f for f in os.listdir(APPROVED_FOLDER)
            if f.endswith(".json")
        ],
        reverse=True
    )

    if files:

        st.write(
            f"Total approved records: {len(files)}"
        )

        for filename in files:

            file_path = os.path.join(
                APPROVED_FOLDER,
                filename
            )

            with st.expander(filename):

                with open(
                    file_path,
                    "r",
                    encoding="utf-8"
                ) as file:

                    saved_data = json.load(file)

                st.json(saved_data)

                st.download_button(
                    "📥 Download Record",
                    data=json.dumps(
                        saved_data,
                        indent=4,
                        ensure_ascii=False
                    ),
                    file_name=filename,
                    mime="application/json",
                    key=f"download_{filename}"
                )

    else:

        st.info(
            "No approved clinical records available yet."
        )


# ==========================================
# APPLICATION TITLE
# ==========================================

st.title("🏥 AI Clinical Documentation Assistant")

st.write(
    """
    AI-powered doctor-patient conversation analysis.

    Convert consultation recordings into structured
    clinical notes and preliminary diagnostic
    considerations for doctor review.
    """
)

st.warning(
    "AI-generated clinical notes and diagnostic "
    "considerations are preliminary. A qualified "
    "doctor must review and validate all information. "
    "The AI does not make final diagnoses or treatment decisions."
)


# ==========================================
# SIDEBAR SETTINGS
# ==========================================

st.sidebar.header("⚙️ Settings")

model_name = st.sidebar.selectbox(
    "Choose Ollama Model",
    ["llama3.2:3b", "llama3:8b", "phi3"]
)


# ==========================================
# PATIENT INFORMATION
# ==========================================

st.header("👤 Patient Consultation")

col1, col2 = st.columns(2)

with col1:
    patient_id = st.text_input(
        "Patient Reference ID (optional)"
    )

with col2:
    doctor_name = st.text_input(
        "Doctor Name (optional)"
    )


# ==========================================
# INPUT TYPE
# ==========================================

input_type = st.radio(
    "Select Consultation Input",
    ["Audio", "Video", "Transcript"],
    horizontal=True
)


# ==========================================
# TRANSCRIPT UPLOAD
# ==========================================

if input_type == "Transcript":

    uploaded_file = st.file_uploader(
        "Upload Consultation Transcript",
        type=["txt"]
    )

    if uploaded_file:

        try:
            transcript = uploaded_file.getvalue().decode(
                "utf-8-sig"
            )

            if transcript != st.session_state.transcript:

                st.session_state.transcript = transcript
                st.session_state.clinical_result = None
                st.session_state.approved_result = None

            st.success("Transcript loaded successfully")

        except UnicodeDecodeError:
            st.error(
                "Please upload a valid UTF-8 text file."
            )


# ==========================================
# AUDIO UPLOAD
# ==========================================

elif input_type == "Audio":

    uploaded_file = st.file_uploader(
        "Upload Consultation Audio",
        type=["mp3", "wav", "m4a"]
    )

    if uploaded_file:

        file_path, file_hash = save_uploaded_file(
            uploaded_file
        )

        if st.session_state.file_hash != file_hash:

            st.session_state.file_hash = file_hash
            st.session_state.transcript = ""
            st.session_state.clinical_result = None
            st.session_state.approved_result = None

        st.audio(file_path)

        if st.button("🎧 Transcribe Consultation"):

            try:

                from transcriber import transcribe

                with st.spinner(
                    "Transcribing doctor-patient conversation..."
                ):

                    transcript = transcribe(file_path)

                st.session_state.transcript = transcript
                st.session_state.clinical_result = None
                st.session_state.approved_result = None

                st.success(
                    "Transcription completed successfully!"
                )

            except Exception as e:

                st.error(f"Transcription failed: {e}")


# ==========================================
# VIDEO UPLOAD
# ==========================================

elif input_type == "Video":

    uploaded_file = st.file_uploader(
        "Upload Consultation Video",
        type=["mp4", "mov", "avi", "mkv"]
    )

    if uploaded_file:

        file_path, file_hash = save_uploaded_file(
            uploaded_file
        )

        if st.session_state.file_hash != file_hash:

            st.session_state.file_hash = file_hash
            st.session_state.transcript = ""
            st.session_state.clinical_result = None
            st.session_state.approved_result = None

        st.video(file_path)

        if st.button("🎬 Transcribe Video"):

            try:

                from transcriber import transcribe

                with st.spinner(
                    "Processing consultation video..."
                ):

                    transcript = transcribe(file_path)

                st.session_state.transcript = transcript
                st.session_state.clinical_result = None
                st.session_state.approved_result = None

                st.success(
                    "Video transcription completed!"
                )

            except Exception as e:

                st.error(
                    f"Video transcription failed: {e}"
                )


# ==========================================
# DISPLAY TRANSCRIPT
# ==========================================

if st.session_state.transcript:

    st.divider()

    st.subheader("📄 Consultation Transcript")

    st.text_area(
        "Transcribed Conversation",
        value=st.session_state.transcript,
        height=200,
        disabled=True
    )


    # ======================================
    # ANALYZE CONSULTATION
    # ======================================

    if st.button(
        "🚀 Generate Clinical Notes",
        type="primary"
    ):

        try:

            with st.spinner(
                "Analyzing consultation using Ollama..."
            ):

                agent = get_agent(model_name)

                result = agent.analyze_conversation(
                    st.session_state.transcript
                )

                st.session_state.clinical_result = result
                st.session_state.approved_result = None

            st.success(
                "Clinical documentation generated!"
            )

        except Exception as e:

            st.error(
                f"Analysis failed: {e}"
            )


# ==========================================
# CLINICAL DOCUMENTATION
# ==========================================

if st.session_state.clinical_result:

    result = st.session_state.clinical_result

    st.divider()

    st.header("📋 Generated Clinical Documentation")

    st.info(
        "The following information was extracted "
        "by AI and requires doctor verification."
    )

    # Patient information

    st.subheader("👤 Patient Information")

    patient = result.get(
        "patient_information", {}
    )

    st.write(
        f"**Patient Name:** "
        f"{patient.get('patient_name', 'Not Mentioned')}"
    )

    st.write(
        f"**Age:** "
        f"{patient.get('age', 'Not Mentioned')}"
    )

    st.write(
        f"**Gender:** "
        f"{patient.get('gender', 'Not Mentioned')}"
    )


    # Chief complaints

    st.subheader("🩺 Chief Complaints")

    complaints = result.get(
        "chief_complaints", []
    )

    if complaints:

        for item in complaints:
            st.write(f"- {item}")

    else:
        st.info("No complaints identified.")


    # History of present illness

    st.subheader("📝 History of Present Illness")

    st.write(
        result.get(
            "history_of_present_illness",
            "Not available"
        )
    )


    # Symptoms

    st.subheader("🌡️ Symptoms")

    symptoms = result.get("symptoms", [])

    if symptoms:

        for symptom in symptoms:
            st.write(f"- {symptom}")

    else:
        st.info("No symptoms identified.")


    # Medical history

    st.subheader("📚 Medical History")

    history = result.get("medical_history", [])

    if history:

        for item in history:
            st.write(f"- {item}")

    else:
        st.info("No medical history mentioned.")


    # Medications

    st.subheader("💊 Medications Mentioned")

    medications = result.get(
        "medications_mentioned", []
    )

    if medications:

        for item in medications:
            st.write(f"- {item}")

    else:
        st.info("No medications mentioned.")


    # Allergies

    st.subheader("⚠️ Allergies")

    allergies = result.get("allergies", [])

    if allergies:

        for item in allergies:
            st.write(f"- {item}")

    else:
        st.info("No allergies mentioned. This does not establish absence of allergies.")


    # Clinical findings

    st.subheader("🔬 Clinical Findings")

    findings = result.get(
        "clinical_findings", []
    )

    if findings:

        for item in findings:
            st.write(f"- {item}")

    else:
        st.info("No clinical findings documented.")


    # Preliminary diagnosis suggestions

    st.divider()

    st.subheader(
        "🧠 Preliminary Diagnostic Considerations"
    )

    st.warning(
        "These are AI-generated considerations, "
        "not confirmed diagnoses. They must be "
        "independently evaluated by the doctor."
    )

    suggestions = result.get(
        "preliminary_diagnostic_considerations",
        []
    )

    if suggestions:

        for index, item in enumerate(suggestions, 1):

            with st.expander(
                f"Consideration {index}"
            ):

                if isinstance(item, dict):

                    st.write(
                        "**Suggestion:**",
                        item.get("suggestion", "")
                    )

                    st.write(
                        "**Supporting Information:**",
                        item.get("supporting_information", "")
                    )

                    st.write(
                        "**Missing Information:**",
                        item.get("missing_information", "")
                    )

                    st.write(
                        "**Status:** Requires clinician review"
                    )

    else:

        st.info(
            "Insufficient information for preliminary "
            "diagnostic considerations."
        )


    # Investigations

    st.subheader("🧪 Investigations Mentioned")

    investigations = result.get(
        "investigations_mentioned", []
    )

    if investigations:

        for item in investigations:
            st.write(f"- {item}")

    else:
        st.info("No investigations mentioned.")


    # Follow-up

    st.subheader("📅 Follow-up Points")

    followups = result.get(
        "follow_up_points", []
    )

    if followups:

        for item in followups:
            st.write(f"- {item}")

    else:
        st.info("No follow-up points identified.")


    # Missing information

    st.subheader("❓ Information Requiring Clarification")

    clarification = result.get(
        "information_requiring_clarification", []
    )

    if clarification:

        for item in clarification:
            st.write(f"- {item}")

    else:
        st.info("No clarification points identified.")


    # ======================================
    # HUMAN IN THE LOOP
    # ======================================

    st.divider()

    st.header("👨‍⚕️ Doctor Review and Validation")

    st.write(
        """
        The doctor must review the AI-generated
        clinical documentation before approving it.

        You can modify the generated JSON below.
        """
    )

    edited_json = st.text_area(
        "Edit Clinical Documentation",
        value=json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        height=400,
        key="edited_clinical_json"
    )

    if st.button(
        "✅ Validate and Approve Clinical Notes",
        type="primary"
    ):

        try:

            reviewed_result = json.loads(edited_json)

            required_keys = set(result.keys())

            if not isinstance(reviewed_result, dict):
                raise ValueError("Expected a JSON object.")

            if not required_keys.issubset(reviewed_result.keys()):
                raise ValueError(
                    "One or more required clinical sections are missing."
                )

            st.session_state.approved_result = reviewed_result

            st.success(
                "Clinical notes approved by the doctor."
            )

        except Exception as e:

            st.error(
                f"Validation failed: {e}"
            )


    # ======================================
    # APPROVED DOCUMENT
    # ======================================

    if st.session_state.approved_result:

        st.divider()

        st.success(
            "Doctor-approved clinical documentation is ready."
        )

        approved_json = json.dumps(
            st.session_state.approved_result,
            indent=4,
            ensure_ascii=False
        )

        st.download_button(
            label="📥 Download Approved Clinical Notes",
            data=approved_json,
            file_name="clinical_notes.json",
            mime="application/json"
        )

        st.download_button(
            label="📄 Download Clinical Notes as Text",
            data=approved_json,
            file_name="clinical_notes.txt",
            mime="text/plain"
        )

        st.caption(
            "Approval records the review action in this "
            "application session. It is not an electronic "
            "signature or a permanent medical record."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "AI Clinical Documentation Assistant | "
    "Human-in-the-Loop Clinical Decision Support"
)

st.caption(
    "AI-generated content must not replace "
    "professional medical judgment."
)
