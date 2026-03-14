"""Generate voiceover using F5-TTS with voice cloning from HeyGen sample."""

import subprocess
import os
import tempfile

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF_AUDIO = os.path.join(PROJECT_DIR, "public", "voice-ref-30s.wav")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "public")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "voiceover.wav")
FINAL_FILE = os.path.join(OUTPUT_DIR, "voiceover.mp3")

REF_TEXT = (
    "So the course came about having issues getting the agent to do what I needed to do. "
    "So I did a bunch of research and found out that if you create these system prompts, "
    "this is just one system prompt, it just came out."
)

NARRATION = (
    "This is PROACTIVE — a constitutional AI safety agent built for the software development lifecycle. "
    "\n\n"
    "Let me walk you through a live demonstration. "
    "\n\n"
    "Here we have a GitLab merge request. A developer has submitted what they claim is a complete feature implementation. "
    "\n\n"
    "At first glance, the code structure looks reasonable. There are files, functions, and even some documentation. "
    "\n\n"
    "But appearances can be deceiving — and that's exactly the kind of problem PROACTIVE was designed to catch. "
    "\n\n"
    "Let's look more closely. The commit message says full implementation — confident language. "
    "\n\n"
    "But when we inspect the actual code, several key functions are empty stubs. "
    "They have the right signatures, the right names, but no real logic inside. "
    "\n\n"
    "This is what we call phantom completion — the code presents a facade of completeness "
    "without delivering on its promises. "
    "\n\n"
    "A traditional code review might miss this. The structure looks right. But the substance is hollow. "
    "\n\n"
    "Now watch what happens when PROACTIVE enters the picture. "
    "\n\n"
    "The agent doesn't just scan for syntax errors or style violations. "
    "It reasons about intent versus implementation. "
    "\n\n"
    "It applies constitutional principles — rules derived from real-world contract failures "
    "and AI safety research — to evaluate whether the code actually does what it claims. "
    "\n\n"
    "Here's the analysis in real time. PROACTIVE has identified an invariant violation. "
    "\n\n"
    "Specifically, it's flagged phantom completion — that's violation class I2 in our constitutional framework. "
    "\n\n"
    "The agent traces evidence through the code paths, connecting the confident claims "
    "in the commit message to the empty function bodies in the actual implementation. "
    "\n\n"
    "This isn't a simple linter finding. This is structured reasoning about the gap "
    "between what was promised and what was delivered. "
    "\n\n"
    "The violation report surfaces another finding — false confident claims, class F1. "
    "\n\n"
    "The developer's language implied certainty and completeness. "
    "The code tells a different story. PROACTIVE catches that dissonance. "
    "\n\n"
    "And here's the enforcement. Based on the constitutional violations detected, "
    "PROACTIVE blocks the merge. The code cannot proceed until the gaps are addressed. "
    "\n\n"
    "This is safety-first development — catching integrity failures before they reach production. "
    "\n\n"
    "PROACTIVE. Constitutional AI safety for the software development lifecycle."
)

print(f"Reference audio: {REF_AUDIO}")
print(f"Output: {FINAL_FILE}")
print(f"Narration length: {len(NARRATION)} chars")
print()
print("Generating voiceover with F5-TTS...")

cmd = [
    "f5-tts_infer-cli",
    "--model", "F5-TTS",
    "--ref_audio", REF_AUDIO,
    "--ref_text", REF_TEXT,
    "--gen_text", NARRATION,
    "--output_dir", OUTPUT_DIR,
]

result = subprocess.run(cmd, capture_output=True, text=True)
print(result.stdout)
if result.stderr:
    print(result.stderr)

# F5-TTS outputs as infer_cli_out.wav in the output dir
default_output = os.path.join(OUTPUT_DIR, "infer_cli_out.wav")
if os.path.exists(default_output):
    # Rename to voiceover.wav
    os.rename(default_output, OUTPUT_FILE)
    print(f"\nRenamed to {OUTPUT_FILE}")

    # Convert to mp3
    subprocess.run([
        "ffmpeg", "-i", OUTPUT_FILE,
        "-codec:a", "libmp3lame", "-q:a", "2",
        "-y", FINAL_FILE
    ], capture_output=True)

    if os.path.exists(FINAL_FILE):
        size = os.path.getsize(FINAL_FILE)
        print(f"Converted to MP3: {FINAL_FILE} ({size // 1024}KB)")
        print("\nDone! Preview with: ffplay public/voiceover.mp3")
    else:
        print("ERROR: MP3 conversion failed")
else:
    print(f"ERROR: Expected output not found at {default_output}")
    print(f"Check {OUTPUT_DIR} for output files")
    # List what's there
    for f in os.listdir(OUTPUT_DIR):
        print(f"  {f}")
