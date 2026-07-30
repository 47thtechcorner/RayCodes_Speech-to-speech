import argparse
import os
import shutil
import subprocess
import sys

def main():
    parser = argparse.ArgumentParser(description="Local AI Behavioral & Salary Negotiation Coach")
    parser.add_argument(
        "--scenario",
        type=str,
        default="Salary Negotiation",
        choices=["Salary Negotiation", "Behavioral STAR Drill", "Competing Offer Leverage", "Promotion & Raise Review"],
        help="Select practice scenario"
    )
    parser.add_argument(
        "--persona",
        type=str,
        default="Tough HR Director",
        choices=["Tough HR Director", "Supportive Hiring Manager", "Executive Recruiter"],
        help="Interviewer persona"
    )
    parser.add_argument("--model", type=str, default="llama3.2:3b", help="Ollama model name")
    parser.add_argument("--stt", type=str, default="parakeet-tdt", help="STT backend")
    parser.add_argument("--tts", type=str, default="kokoro", help="TTS backend")
    parser.add_argument("--api-base", type=str, default="http://127.0.0.1:11434/v1", help="Ollama API URL")

    args = parser.parse_args()

    print("=" * 70)
    print("🗣️ LOCAL AI BEHAVIORAL & SALARY NEGOTIATION COACH")
    print("=" * 70)
    print(f"🎯 Scenario:          {args.scenario}")
    print(f"👤 Persona:           {args.persona}")
    print(f"🤖 LLM Model:         Ollama ({args.model})")
    print(f"🎙️ STT Engine:        {args.stt}")
    print(f"🔊 TTS Engine:        {args.tts}")
    print("=" * 70)

    # Load HR Context from file
    hr_context_text = ""
    if os.path.exists("hr_context.txt"):
        with open("hr_context.txt", "r", encoding="utf-8") as f:
            hr_context_text = f.read()

    # Prompt Engineering for Negotiation & Behavioral Coaching
    if "Salary" in args.scenario or "Offer" in args.scenario or "Raise" in args.scenario:
        system_prompt = (
            f"You are a {args.persona} role-playing a live compensation negotiation with a job candidate. "
            f"Here is your official company HR policy and compensation context:\n\n"
            f"--- HR CONTEXT START ---\n{hr_context_text}\n--- HR CONTEXT END ---\n\n"
            f"MANDATORY INSTRUCTION: In every response, you MUST reference the specific figures, share amounts, dollar limits, or timelines from the HR context above (e.g. 12,000 shares over 4 years, $175,000 to $210,000 salary range, 6-month review, $25,000 sign-on bonus). "
            f"Do NOT give vague replies like 'I will check' or 'I will review'. State the exact company policy numbers and your decision clearly. "
            f"CRITICAL REQUIREMENT: Speak directly to the candidate. NEVER output internal thoughts, reasoning blocks, or <think> tags. Keep responses to 2-3 detailed sentences."
        )
    else:
        system_prompt = (
            f"You are a {args.persona} conducting a behavioral interview using the STAR method (Situation, Task, Action, Result). "
            f"Here is your official company context:\n\n"
            f"--- HR CONTEXT START ---\n{hr_context_text}\n--- HR CONTEXT END ---\n\n"
            f"MANDATORY INSTRUCTION: Reference specific team policies, milestones, and salary bands from the HR context above in your questions and feedback. "
            f"CRITICAL REQUIREMENT: Speak directly to the candidate. NEVER output internal thoughts, reasoning blocks, or <think> tags. Keep responses to 2-3 detailed sentences."
        )

    # Locate executable
    exec_path = (
        shutil.which("speech-to-speech")
        or os.path.join(sys.prefix, "Scripts", "speech-to-speech.exe")
        or os.path.join(os.path.dirname(sys.executable), "Scripts", "speech-to-speech.exe")
    )

    target_bin = exec_path if (exec_path and os.path.exists(exec_path)) else "speech-to-speech"

    cmd = [
        target_bin,
        "--mode", "local",
        "--stt", args.stt,
        "--tts", args.tts,
        "--llm_backend", "chat-completions",
        "--responses_api_base_url", args.api_base,
        "--model_name", args.model,
        "--responses_api_api_key", "ollama",
        "--init_chat_prompt", system_prompt
    ]

    # Environment Setup for Windows & D: drive cache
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

    print("\n🚀 Starting Live Negotiation Session... Press Ctrl+C to stop.")
    
    try:
        proc = subprocess.Popen(cmd, env=env)
        proc.wait()
    except KeyboardInterrupt:
        print("\n🛑 Session ended.")
        if proc:
            proc.terminate()
            proc.wait(timeout=2)
    except Exception as e:
        print(f"\n❌ Error launching CLI session: {e}")

if __name__ == "__main__":
    main()
