import os
import subprocess
import sys
import streamlit as st

st.set_page_config(
    page_title="Behavioral & Salary Negotiation Coach",
    page_icon="🗣️",
    layout="wide"
)

# Initialize Session State
if "interview_proc" not in st.session_state:
    st.session_state.interview_proc = None

def is_process_running():
    proc = st.session_state.interview_proc
    return proc is not None and proc.poll() is None

# Header & Hero Banner
st.title("🗣️ Local AI Behavioral & Salary Negotiation Coach")
st.caption("Master high-stakes compensation negotiation & STAR behavioral scenarios with local AI voice feedback")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("⚙️ Session Configuration")
    
    scenario = st.selectbox(
        "Select Practice Scenario",
        ["Salary Negotiation", "Behavioral STAR Drill", "Competing Offer Leverage", "Promotion & Raise Review"],
        index=0
    )
    
    persona = st.selectbox(
        "Interviewer / HR Persona",
        ["Tough HR Director", "Supportive Hiring Manager", "Executive Recruiter"],
        index=0
    )
    
    stt_backend = st.selectbox("Speech-to-Text (STT) Backend", ["parakeet-tdt", "whisper", "faster-whisper"], index=0)
    tts_backend = st.selectbox("Text-to-Speech (TTS) Backend", ["kokoro", "pocket"], index=0)
    
    installed_models = ["llama3.2:3b", "qwen3:4b", "granite4.1:3b", "granite-direct:latest"]
    model_name = st.selectbox("Ollama Model Name", installed_models, index=0)
    api_base_url = st.text_input("Responses API Base URL", value="http://127.0.0.1:11434/v1")

    # Load HR Context from file
    hr_context_text = ""
    if os.path.exists("hr_context.txt"):
        with open("hr_context.txt", "r", encoding="utf-8") as f:
            hr_context_text = f.read()

    # Prompt Engineering for Negotiation & Behavioral Coaching
    if "Salary" in scenario or "Offer" in scenario or "Raise" in scenario:
        system_prompt = (
            f"You are a {persona} role-playing a live compensation negotiation with a job candidate. "
            f"Here is your official company HR policy and compensation context:\n\n"
            f"--- HR CONTEXT START ---\n{hr_context_text}\n--- HR CONTEXT END ---\n\n"
            f"MANDATORY INSTRUCTION: In every response, you MUST reference the specific figures, share amounts, dollar limits, or timelines from the HR context above (e.g. 12,000 shares over 4 years, $175,000 to $210,000 salary range, 6-month review, $25,000 sign-on bonus). "
            f"Do NOT give vague replies like 'I will check' or 'I will review'. State the exact company policy numbers and your decision clearly. "
            f"CRITICAL REQUIREMENT: Speak directly to the candidate. NEVER output internal thoughts, reasoning blocks, or <think> tags. Keep responses to 2-3 detailed sentences."
        )
    else:
        system_prompt = (
            f"You are a {persona} conducting a behavioral interview using the STAR method (Situation, Task, Action, Result). "
            f"Here is your official company context:\n\n"
            f"--- HR CONTEXT START ---\n{hr_context_text}\n--- HR CONTEXT END ---\n\n"
            f"MANDATORY INSTRUCTION: Reference specific team policies, milestones, and salary bands from the HR context above in your questions and feedback. "
            f"CRITICAL REQUIREMENT: Speak directly to the candidate. NEVER output internal thoughts, reasoning blocks, or <think> tags. Keep responses to 2-3 detailed sentences."
        )

    with st.expander("📄 View Active System Prompt", expanded=False):
        st.info(system_prompt)

    st.markdown("---")
    
    btn_col1, btn_col2 = st.columns(2)
    
    with btn_col1:
        start_disabled = is_process_running()
        if st.button("🚀 Start Negotiation", use_container_width=True, type="primary", disabled=start_disabled):
            import shutil
            exec_path = (
                shutil.which("speech-to-speech")
                or os.path.join(sys.prefix, "Scripts", "speech-to-speech.exe")
                or os.path.join(os.path.dirname(sys.executable), "Scripts", "speech-to-speech.exe")
            )
            
            target_bin = exec_path if (exec_path and os.path.exists(exec_path)) else "speech-to-speech"
            
            cmd = [
                target_bin,
                "--mode", "local",
                "--stt", stt_backend,
                "--tts", tts_backend,
                "--llm_backend", "chat-completions",
                "--responses_api_base_url", api_base_url,
                "--model_name", model_name,
                "--responses_api_api_key", "ollama",
                "--init_chat_prompt", system_prompt
            ]
            
            os.makedirs(r"D:\temp_cache", exist_ok=True)
            env = os.environ.copy()
            env["TEMP"] = r"D:\temp_cache"
            env["TMP"] = r"D:\temp_cache"
            env["HF_HOME"] = r"D:\temp_cache\hf"
            env["TORCH_HOME"] = r"D:\temp_cache\torch"
            env["OPENBLAS_NUM_THREADS"] = "1"
            env["OMP_NUM_THREADS"] = "1"
            env["MKL_NUM_THREADS"] = "1"
            env["PYTHONIOENCODING"] = "utf-8"
            env["PYTHONUTF8"] = "1"
            env["SYSTEM_PROMPT"] = system_prompt
            env["SYSTEM_PROMPT"] = system_prompt
            
            try:
                proc = subprocess.Popen(cmd, env=env)
                st.session_state.interview_proc = proc
                st.success(f"Negotiation Coach launched! (PID: {proc.pid})")
                st.rerun()
            except FileNotFoundError:
                st.error("⚠️ `speech-to-speech` CLI tool is not found.")
            except Exception as e:
                st.error(f"Failed to start coach process: {e}")
                
    with btn_col2:
        stop_disabled = not is_process_running()
        if st.button("🛑 Stop Negotiation", use_container_width=True, type="secondary", disabled=stop_disabled):
            proc = st.session_state.interview_proc
            if proc:
                try:
                    proc.terminate()
                    proc.wait(timeout=3)
                except Exception:
                    proc.kill()
                st.session_state.interview_proc = None
                st.warning("Session terminated.")
                st.rerun()

with col2:
    st.subheader("📊 Session Status & Control")
    
    if is_process_running():
        pid = st.session_state.interview_proc.pid
        st.success(f"🟢 **STATUS: COACHING ACTIVE** (Process PID: `{pid}`)")
        st.info("🎙️ Speak into your microphone. The Coach will respond in real-time.")
    else:
        st.error("🔴 **STATUS: SESSION INACTIVE**")
        st.write("Click **Start Negotiation** on the left to initiate the voice loop.")

    st.markdown("---")
    st.subheader("📜 Sample Negotiation Transcript")
    
    if os.path.exists("demo_output.md"):
        with open("demo_output.md", "r", encoding="utf-8") as f:
            demo_content = f.read()
            
        st.download_button(
            label="📥 Download Session Transcript (.md)",
            data=demo_content,
            file_name="negotiation_transcript.md",
            mime="text/markdown",
            use_container_width=True
        )
        
        with st.expander("👁️ Preview Sample Transcript", expanded=True):
            st.markdown(demo_content)
    else:
        st.write("No transcript available.")
