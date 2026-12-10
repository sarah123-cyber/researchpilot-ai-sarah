
import os
import json
import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
from streamlit_mic_recorder import speech_to_text



from research_engine import run_research

# --------------------------------
# Application configuration
# --------------------------------

st.set_page_config(
    page_title="ResearchPilot AI Sarah",
    page_icon="🔎",
    layout="wide"
)

# --------------------------------
# API key configuration
# --------------------------------

# For deployment, configure these in Streamlit Cloud Secrets.
# For local testing, environment variables can also be used.

try:
    for key in ["GEMINI_API_KEY", "TAVILY_API_KEY"]:
        if key in st.secrets:
            os.environ[key] = st.secrets[key]
except Exception:
    pass

# --------------------------------
# Branding
# --------------------------------

logo_path = "researchpilot_assets/logo.png"

if os.path.exists(logo_path):
    st.image(logo_path, width=220)

st.title("ResearchPilot AI Sarah")
st.subheader("Autonomous Research Intelligence")

st.markdown(
    "Your AI research assistant for planning, "
    "web research, evidence assessment, and reporting."
)

st.divider()

# --------------------------------
# Research input
# --------------------------------

st.header("Start Your Research")

research_question = st.text_area(
    "What would you like to research?",
    placeholder="Example: Analyze the electric vehicle market in India.",
    height=120
)
voice_question = speech_to_text(
    language="en",
    start_prompt="🎤 Start speaking",
    stop_prompt="⏹️ Stop recording",
    key="research_voice_input"
)

if voice_question:
    research_question = voice_question
    st.success("Voice question captured!")

run_button = st.button(
    "Start Autonomous Research",
    type="primary",
    use_container_width=True
)

# --------------------------------
# Execute research
# --------------------------------

if run_button:

    if not research_question.strip():
        st.warning("Please enter a research question.")

    elif not os.environ.get("GEMINI_API_KEY") or not os.environ.get("TAVILY_API_KEY"):
        st.error(
            "API keys are missing. Configure GEMINI_API_KEY "
            "and TAVILY_API_KEY in your application secrets."
        )

    else:
        try:
            with st.spinner(
                "Sarah is researching your question. Please wait..."
            ):
                result, logs = run_research(research_question)

            st.success("Research completed successfully!")

            # --------------------------------
            # Performance metrics
            # --------------------------------

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Research Iterations",
                result["research_iteration"]
            )

            col2.metric(
                "Unique Sources",
                len(result["research_findings"])
            )

            col3.metric(
                "Evidence Coverage",
                f"{result['evidence_assessment']['coverage']:.1%}"
            )

            # --------------------------------
            # Research report
            # --------------------------------

            st.header("Final Research Report")

            report = result["final_report"]

            st.markdown(report)

            components.html(
                f"""
                <div style="padding:10px;">
                    <button id="speakSarah"
                        style="padding:12px 20px; font-size:16px; cursor:pointer;">
                        🔊 Listen to Sarah
                    </button>
                    <button id="stopSarah"
                        style="padding:12px 20px; font-size:16px; cursor:pointer;">
                        ⏹️ Stop speaking
                    </button>
                    <p id="speechStatus">Sarah is ready to speak.</p>
                </div>

                <script>
                const text = {json.dumps(report)};

                const speakButton = document.getElementById("speakSarah");
                const stopButton = document.getElementById("stopSarah");
                const status = document.getElementById("speechStatus");

                speakButton.onclick = function() {{
                    if (!("speechSynthesis" in window)) {{
                        status.textContent = "Speech is not supported by this browser.";
                        return;
                    }}

                    window.speechSynthesis.cancel();

                    const speech = new SpeechSynthesisUtterance(text);
                    speech.lang = "en-US";
                    speech.rate = 1;

                    speech.onstart = () => status.textContent = "Sarah is speaking...";
                    speech.onend = () => status.textContent = "Sarah has finished speaking.";
                    speech.onerror = (event) => status.textContent = "Speech error: " + event.error;

                    window.speechSynthesis.speak(speech);
                }};

                stopButton.onclick = function() {{
                    window.speechSynthesis.cancel();
                    status.textContent = "Speaking stopped.";
                }};
                </script>
                """,
                height=130,
            )

            st.download_button(
                "Download Research Report",
                data=report,
                file_name="researchpilot_report.md",
                mime="text/markdown"
            )

            # --------------------------------
            # Activity log
            # --------------------------------

            with st.expander("View Agent Execution History"):

                log_df = pd.DataFrame(logs)

                st.dataframe(
                    log_df,
                    use_container_width=True
                )

            # --------------------------------
            # Verification summary
            # --------------------------------

            verification = result["verification_results"]

            with st.expander("View Fact Verification Results"):

                st.write(
                    "Verified claims:",
                    len(verification.verified_claims)
                )

                st.write(
                    "Unsupported claims:",
                    len(verification.unsupported_claims)
                )

                st.write(
                    "Conflicting information:",
                    len(verification.conflicting_information)
                )

                st.write(
                    verification.overall_assessment
                )

        except Exception as error:
            st.error("Research execution failed.")
            st.exception(error)

# --------------------------------
# Footer
# --------------------------------

st.divider()

st.caption(
    "ResearchPilot AI Sarah | Autonomous Research Intelligence"
)
