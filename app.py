
import streamlit as st
import json

from datetime import datetime

from backend.ai_agent import (
    generate_troubleshooting_advice,
    find_similar_repairs
)

from backend.incident_manager import (
    initialize_database,
    add_incident,
    get_all_incidents,
    save_repair_outcome
)


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="FixTrail AI",
    page_icon="🔧",
    layout="wide"
)

initialize_database()


# ---------------------------------
# CUSTOM DESIGN
# ---------------------------------

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.hero {
    background: linear-gradient(120deg, #102a43, #176b87);
    padding: 28px;
    border-radius: 16px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 34px;
}

.hero p {
    color: #d9edf7;
    font-size: 16px;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e1e7ef;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------
# DATABASE AND SESSION STATE
# ---------------------------------

if "incidents" not in st.session_state:
    st.session_state.incidents = get_all_incidents()

if "latest_analysis" not in st.session_state:
    st.session_state.latest_analysis = None

if "demo_analysis" not in st.session_state:
    st.session_state.demo_analysis = None


def refresh_incidents():
    st.session_state.incidents = get_all_incidents()


# ---------------------------------
# SIDEBAR
# ---------------------------------

st.sidebar.title("🔧 FixTrail AI")
st.sidebar.caption("Every Repair Teaches the Next")

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Report a Problem",
        "Record Repair Outcome",
        "Repair History",
        "Hindsight Learning Demo",
        "About FixTrail"
    ]
)

st.sidebar.divider()

st.sidebar.success("AI Memory System Active")
st.sidebar.caption("Powered by Groq + Hindsight")


# ---------------------------------
# DASHBOARD
# ---------------------------------

if page == "Dashboard":

    refresh_incidents()

    incidents = st.session_state.incidents

    total = len(incidents)

    resolved = sum(
        1 for item in incidents
        if item["status"] == "Resolved"
    )

    pending = total - resolved

    st.markdown("""
    <div class="hero">
        <h1>🔧 FixTrail AI</h1>
        <p>Every Repair Teaches the Next.</p>
        <p>Adaptive Industrial Maintenance Intelligence Platform</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Maintenance Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Incidents", total)
    col2.metric("Resolved Incidents", resolved)
    col3.metric("Pending Incidents", pending)

    st.divider()

    st.subheader("Recent Machine Incidents")

    if incidents:

        for incident in incidents[:8]:

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.markdown(
                        f"**🔧 {incident['machine']}**"
                    )

                    st.write(incident["symptoms"])

                    st.caption(
                        f"Machine Type: {incident['machine_type']}"
                    )

                with col2:

                    if incident["status"] == "Resolved":
                        st.success("Resolved")
                    else:
                        st.warning("Pending")

                    st.caption(
                        f"Incident #{incident['id']}"
                    )

    else:

        st.info(
            "No incidents recorded yet. "
            "Report your first machine problem to begin."
        )

    st.divider()

    st.subheader("How FixTrail AI Works")

    col1, col2, col3 = st.columns(3)

    col1.info(
        "**1. Report**\n\n"
        "Technicians record machine failures."
    )

    col2.info(
        "**2. Recall**\n\n"
        "Hindsight retrieves relevant historical repairs."
    )

    col3.info(
        "**3. Learn**\n\n"
        "Verified repair outcomes become future memories."
    )


# ---------------------------------
# REPORT A PROBLEM
# ---------------------------------

elif page == "Report a Problem":

    st.title("📝 Report a Machine Problem")

    st.write(
        "Record a machine failure and let FixTrail AI "
        "analyse relevant historical repair experiences."
    )

    with st.form("incident_form"):

        machine = st.text_input(
            "Machine Name or ID",
            placeholder="Example: Pump P-108"
        )

        machine_type = st.selectbox(
            "Machine Type",
            [
                "Motor",
                "Pump",
                "Compressor",
                "Conveyor",
                "Other"
            ]
        )

        symptoms = st.text_area(
            "Describe the machine problem",
            placeholder="Describe the symptoms clearly..."
        )

        error_code = st.text_input(
            "Error Code (optional)",
            placeholder="Example: E301"
        )

        submitted = st.form_submit_button(
            "🚀 Submit Incident",
            use_container_width=True
        )

        if submitted:

            if machine.strip() and symptoms.strip():

                incident = {
                    "id": 0,
                    "machine": machine.strip(),
                    "type": machine_type,
                    "symptoms": symptoms.strip(),
                    "error_code": error_code.strip(),
                    "status": "Pending",
                    "created_at": datetime.now().strftime(
                        "%d-%m-%Y %H:%M"
                    )
                }

                incident["id"] = add_incident(incident)

                refresh_incidents()

                st.session_state.latest_analysis = None

                st.success(
                    f"Incident #{incident['id']} recorded successfully!"
                )

                try:

                    with st.spinner(
                        "🧠 FixTrail AI is recalling memories "
                        "and analysing the incident..."
                    ):

                        analysis = generate_troubleshooting_advice(
                            machine_type,
                            symptoms.strip(),
                            error_code.strip()
                        )

                    st.session_state.latest_analysis = analysis

                except Exception as error:

                    st.warning(
                        "The incident was saved, but AI analysis "
                        "could not be completed. Please check the "
                        "Groq and Hindsight connections and try again."
                    )

                    st.caption(str(error))

            else:

                st.error(
                    "Please enter the machine name and symptoms."
                )

    if st.session_state.latest_analysis:

        st.divider()

        st.subheader("🧠 FixTrail AI Analysis")

        st.caption(
            "AI-generated suggestions informed by historical "
            "Hindsight memories."
        )

        st.markdown(
            st.session_state.latest_analysis
        )

        st.warning(
            "AI suggestions are unverified hypotheses, not "
            "confirmed diagnoses or repair instructions. "
            "Qualified technicians must follow approved procedures."
        )


# ---------------------------------
# RECORD REPAIR OUTCOME
# ---------------------------------

elif page == "Record Repair Outcome":

    refresh_incidents()

    st.title("🛠️ Record Technician Repair Outcome")

    st.write(
        "Save verified repair knowledge so future incidents "
        "can benefit from previous experience."
    )

    if not st.session_state.incidents:

        st.info(
            "No incidents available. Please report a problem first."
        )

    else:

        incident_options = {
            f"Incident #{item['id']} - {item['machine']}": item
            for item in st.session_state.incidents
        }

        selected_incident = st.selectbox(
            "Select Machine Incident",
            list(incident_options.keys())
        )

        incident = incident_options[selected_incident]

        with st.container(border=True):

            st.write("**Machine:**", incident["machine"])

            st.write(
                "**Reported Problem:**",
                incident["symptoms"]
            )

            st.write(
                "**Current Status:**",
                incident["status"]
            )

        with st.form("repair_outcome_form"):

            confirmed_cause = st.text_input(
                "Technician-confirmed cause",
                value=incident.get("confirmed_cause") or ""
            )

            repair_action = st.text_area(
                "Repair action performed",
                value=incident.get("repair_action") or ""
            )

            outcome_options = [
                "Successfully Resolved",
                "Not Resolved"
            ]

            current_outcome = incident.get("outcome")

            default_index = (
                outcome_options.index(current_outcome)
                if current_outcome in outcome_options
                else 0
            )

            outcome = st.selectbox(
                "Repair outcome",
                outcome_options,
                index=default_index
            )

            submitted = st.form_submit_button(
                "💾 Save Repair Outcome",
                use_container_width=True
            )

            if submitted:

                if (
                    confirmed_cause.strip()
                    and repair_action.strip()
                ):

                    try:

                        memory_status = save_repair_outcome(
                            incident["id"],
                            confirmed_cause.strip(),
                            repair_action.strip(),
                            outcome
                        )

                        refresh_incidents()

                        st.success(
                            "Technician repair outcome saved successfully!"
                        )

                        if memory_status == "saved":

                            st.success(
                                "New repair knowledge successfully "
                                "stored in Hindsight!"
                            )

                        elif memory_status == "already_saved":

                            st.info(
                                "This unchanged repair record was "
                                "already stored in Hindsight. "
                                "No duplicate submission was made."
                            )

                        elif memory_status == "failed":

                            st.warning(
                                "The repair was saved in SQLite, "
                                "but Hindsight storage failed. "
                                "You can retry by saving the repair "
                                "outcome again."
                            )

                        else:

                            st.warning(
                                "The repair was saved, but it was "
                                "not eligible for Hindsight storage."
                            )

                    except Exception as error:

                        st.error(
                            "Could not save the repair outcome."
                        )

                        st.caption(str(error))

                else:

                    st.error(
                        "Please complete the confirmed cause "
                        "and repair action."
                    )


# ---------------------------------
# REPAIR HISTORY
# ---------------------------------

elif page == "Repair History":

    refresh_incidents()

    st.title("📚 Repair History")

    st.write(
        "Review previous machine incidents and technician outcomes."
    )

    if st.session_state.incidents:

        st.dataframe(
            st.session_state.incidents,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Download Incident History",
            data=json.dumps(
                st.session_state.incidents,
                indent=4
            ),
            file_name="fixtrail_incident_history.json",
            mime="application/json"
        )

    else:

        st.info("No repair records available yet.")


# ---------------------------------
# HINDSIGHT LEARNING DEMO
# ---------------------------------

elif page == "Hindsight Learning Demo":

    refresh_incidents()

    st.title("🧠 Hindsight Learning Demo")

    st.write(
        "See how FixTrail AI remembers verified repair experiences "
        "and recalls them when similar machine problems occur."
    )

    st.info(
        "This demonstration uses recorded incident data and actual "
        "Hindsight memory retrieval."
    )

    # STEP 1: VERIFIED REPAIR KNOWLEDGE

    st.subheader("1. Technician-Verified Repair Knowledge")

    verified_incidents = [
        item for item in st.session_state.incidents
        if item.get("confirmed_cause")
        and item.get("repair_action")
        and item.get("outcome") == "Successfully Resolved"
    ]

    if verified_incidents:

        st.success(
            f"{len(verified_incidents)} successfully resolved "
            "repair record(s) found in the incident database."
        )

        for item in verified_incidents:

            with st.container(border=True):

                st.markdown(
                    f"**Incident #{item['id']} — {item['machine']}**"
                )

                st.write("**Symptoms:**", item["symptoms"])

                st.write(
                    "**Confirmed cause:**",
                    item["confirmed_cause"]
                )

                st.write(
                    "**Repair action:**",
                    item["repair_action"]
                )

                st.write(
                    "**Outcome:**",
                    item["outcome"]
                )

    else:

        st.warning(
            "No successfully resolved repair records are available yet. "
            "Record a technician-confirmed repair first."
        )

    st.divider()

    # STEP 2: RECALL HISTORICAL MEMORIES

    st.subheader("2. Recall Similar Repairs from Hindsight")

    if verified_incidents:

        selected_repair = st.selectbox(
            "Choose a previous repair to investigate",
            verified_incidents,
            format_func=lambda item:
                f"Incident #{item['id']} - {item['machine']}"
        )

        if st.button(
            "🔍 Recall Historical Memories",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Hindsight is searching its persistent memory..."
                ):

                    memories = find_similar_repairs(
                        selected_repair["machine_type"],
                        selected_repair["symptoms"],
                        selected_repair.get("error_code") or ""
                    )

                if memories:

                    st.success(
                        f"Hindsight returned {len(memories)} "
                        "historical memory result(s)."
                    )

                    for index, memory in enumerate(
                        memories,
                        start=1
                    ):

                        with st.container(border=True):

                            st.markdown(
                                f"**Historical Memory {index}**"
                            )

                            st.write(memory)

                else:

                    st.info(
                        "No relevant historical memories were returned "
                        "for this query."
                    )

            except Exception as error:

                st.error(
                    "Hindsight memory retrieval failed. "
                    "Check the connection and try again."
                )

                st.caption(str(error))

    st.divider()

    # STEP 3: TEST A NEW INCIDENT

    st.subheader("3. Test Learning on a New Incident")

    st.write(
        "Enter a new fictional machine incident. FixTrail AI will "
        "search Hindsight for relevant historical repair experiences."
    )

    with st.form("hindsight_learning_test"):

        demo_machine_type = st.selectbox(
            "Machine Type",
            ["Pump", "Motor", "Compressor", "Conveyor", "Other"],
            key="demo_machine_type"
        )

        demo_symptoms = st.text_area(
            "New Incident Symptoms",
            placeholder=(
                "Example: A pump shows unusual vibration "
                "and reduced water pressure."
            ),
            key="demo_symptoms"
        )

        demo_error_code = st.text_input(
            "Error Code (optional)",
            key="demo_error_code"
        )

        run_demo = st.form_submit_button(
            "🚀 Run Hindsight Learning Test",
            use_container_width=True
        )

        if run_demo:

            if demo_symptoms.strip():

                try:

                    with st.spinner(
                        "Recalling historical knowledge and analysing "
                        "the new incident..."
                    ):

                        demo_analysis = generate_troubleshooting_advice(
                            demo_machine_type,
                            demo_symptoms.strip(),
                            demo_error_code.strip()
                        )

                    st.session_state.demo_analysis = demo_analysis

                except Exception as error:

                    st.session_state.demo_analysis = None

                    st.error(
                        "The learning test could not be completed. "
                        "Check your Hindsight and Groq connections."
                    )

                    st.caption(str(error))

            else:

                st.error("Please enter the new incident symptoms.")

    if st.session_state.demo_analysis:

        st.divider()

        st.subheader("4. AI Analysis Using Historical Knowledge")

        st.markdown(
            st.session_state.demo_analysis
        )

        st.warning(
            "Possible causes are AI-generated hypotheses, not "
            "confirmed diagnoses. Physical checks must only be "
            "performed by qualified personnel under approved "
            "safety procedures."
        )

    st.divider()

    st.caption(
        "FixTrail AI uses Hindsight for persistent memory and Groq "
        "for AI-assisted analysis. This is a decision-support demo, "
        "not an autonomous repair system. Use fictional data only."
    )


# ---------------------------------
# ABOUT FIXTRAIL AI
# ---------------------------------

elif page == "About FixTrail":

    st.title("🌟 About FixTrail AI")

    st.markdown("""
    ### Every Repair Teaches the Next.

    FixTrail AI is an adaptive industrial maintenance
    intelligence agent that learns from technician-confirmed
    repair experiences.

    ### Core Features

    - Machine failure reporting.
    - Persistent historical repair memory.
    - AI-powered troubleshooting suggestions.
    - Technician-confirmed repair outcome recording.
    - Reusable maintenance knowledge.
    - Historical incident tracking.
    - Duplicate memory submission prevention.

    ### Technology Stack

    | Technology | Purpose |
    |---|---|
    | Python | Backend programming |
    | Streamlit | Web application |
    | Groq | AI analysis |
    | Hindsight | Persistent memory |
    | SQLite | Incident database |

    ### Our Innovation

    Every technician-confirmed repair becomes useful
    historical knowledge. When a similar failure occurs,
    FixTrail AI can recall previous experiences and provide
    contextual suggestions.

    ### Safety First

    FixTrail AI is a decision-support tool, not an autonomous
    repair system. AI-generated causes are not confirmed
    diagnoses. Qualified technicians must follow approved
    maintenance procedures and safety requirements.
    """)
