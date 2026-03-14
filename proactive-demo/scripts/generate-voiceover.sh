#!/bin/bash
set -euo pipefail

# --- Load .env if present ---
SCRIPT_DIR="$(dirname "$0")"
if [ -f "${SCRIPT_DIR}/../.env" ]; then
  set -a
  source "${SCRIPT_DIR}/../.env"
  set +a
fi

# --- Config ---
API_KEY="${ELEVENLABS_API_KEY:?Please export ELEVENLABS_API_KEY or add it to .env}"
VOICE_SAMPLE="$(dirname "$0")/../public/voice-sample-heygen.mp3"
OUTPUT_FILE="$(dirname "$0")/../public/voiceover.mp3"
VOICE_NAME="Corey-PROACTIVE-Demo"

echo "=== Step 1: Clone voice from sample ==="

CLONE_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "https://api.elevenlabs.io/v1/voices/add" \
  -H "xi-api-key: ${API_KEY}" \
  -F "name=${VOICE_NAME}" \
  -F "description=Corey Alejandro voice clone for PROACTIVE demo" \
  -F "files=@${VOICE_SAMPLE}")

HTTP_CODE=$(echo "$CLONE_RESPONSE" | tail -n1)
CLONE_BODY=$(echo "$CLONE_RESPONSE" | sed '$d')
VOICE_ID=$(echo "$CLONE_BODY" | python3 -c 'import sys, json; d = json.load(sys.stdin); print(d.get("voice_id", ""))' 2>/dev/null)

if [ -z "$VOICE_ID" ]; then
  echo "ERROR: Voice clone failed. HTTP ${HTTP_CODE}. Response:"
  echo "$CLONE_BODY"

  # Check if voice already exists
  echo ""
  echo "Checking for existing voice..."
  EXISTING=$(curl -s "https://api.elevenlabs.io/v1/voices" -H "xi-api-key: ${API_KEY}" | \
    python3 -c "import sys, json; data = json.load(sys.stdin); print(next((v['voice_id'] for v in data.get('voices', []) if '${VOICE_NAME}' in v['name']), ''))" 2>/dev/null)

  if [ -n "$EXISTING" ]; then
    VOICE_ID="$EXISTING"
    echo "Found existing voice clone: ${VOICE_ID}"
  else
    echo "No existing clone found. Exiting."
    exit 1
  fi
else
  echo "Voice cloned! ID: ${VOICE_ID}"
fi

echo ""
echo "=== Step 2: Generate voiceover ==="

# Full narration script - one continuous text
read -r -d '' NARRATION << 'SCRIPT' || true
This is PROACTIVE — a constitutional AI safety agent built for the software development lifecycle.

Let me walk you through a live demonstration.

Here we have a GitLab merge request. A developer has submitted what they claim is a complete feature implementation.

At first glance, the code structure looks reasonable. There are files, functions, and even some documentation.

But appearances can be deceiving — and that's exactly the kind of problem PROACTIVE was designed to catch.

Let's look more closely. The commit message says "full implementation" — confident language.

But when we inspect the actual code, several key functions are empty stubs. They have the right signatures, the right names, but no real logic inside.

This is what we call phantom completion — the code presents a facade of completeness without delivering on its promises.

A traditional code review might miss this. The structure looks right. But the substance is hollow.

Now watch what happens when PROACTIVE enters the picture.

The agent doesn't just scan for syntax errors or style violations. It reasons about intent versus implementation.

It applies constitutional principles — rules derived from real-world contract failures and AI safety research — to evaluate whether the code actually does what it claims.

Here's the analysis in real time. PROACTIVE has identified an invariant violation.

Specifically, it's flagged phantom completion — that's violation class I2 in our constitutional framework.

The agent traces evidence through the code paths, connecting the confident claims in the commit message to the empty function bodies in the actual implementation.

This isn't a simple linter finding. This is structured reasoning about the gap between what was promised and what was delivered.

The violation report surfaces another finding — false confident claims, class F1.

The developer's language implied certainty and completeness. The code tells a different story. PROACTIVE catches that dissonance.

And here's the enforcement. Based on the constitutional violations detected, PROACTIVE blocks the merge. The code cannot proceed until the gaps are addressed.

This is safety-first development — catching integrity failures before they reach production.

PROACTIVE. Constitutional AI safety for the software development lifecycle.
SCRIPT

echo "Sending narration to ElevenLabs TTS..."
echo "Text length: ${#NARRATION} characters"

curl -s -X POST "https://api.elevenlabs.io/v1/text-to-speech/${VOICE_ID}" \
  -H "xi-api-key: ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d "$(python3 -c "
import json
text = '''${NARRATION}'''
print(json.dumps({
    'text': text,
    'model_id': 'eleven_multilingual_v2',
    'voice_settings': {
        'stability': 0.6,
        'similarity_boost': 0.85,
        'style': 0.35,
        'use_speaker_boost': True
    }
}))
")" \
  --output "${OUTPUT_FILE}"

# Verify output
if [ -f "$OUTPUT_FILE" ] && [ "$(wc -c < "$OUTPUT_FILE")" -gt 1000 ]; then
  DURATION=$(ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$OUTPUT_FILE" 2>/dev/null || echo "unknown")
  SIZE=$(du -h "$OUTPUT_FILE" | cut -f1)
  echo ""
  echo "=== Done! ==="
  echo "Output: ${OUTPUT_FILE}"
  echo "Size: ${SIZE}"
  echo "Duration: ${DURATION}s"
  echo ""
  echo "Preview with: ffplay ${OUTPUT_FILE}"
else
  echo ""
  echo "ERROR: Output file is too small or missing. The API may have returned an error."
  echo "Check the file contents:"
  file "$OUTPUT_FILE"
  head -c 500 "$OUTPUT_FILE"
fi
