#!/bin/bash
# Self-Improvement Error Detector
# Triggers when bash commands return non-zero exit codes

# This script is meant to be called by agent hooks after Bash tool usage
# The agent should pass the exit code and command as arguments

EXIT_CODE=${1:-0}
COMMAND="$2"
OUTPUT="$3"

if [ "$EXIT_CODE" -ne 0 ]; then
    echo "⚠️  Command failed with exit code $EXIT_CODE"
    echo "   Consider logging this error to .learnings/ERRORS.md"
    echo ""
    echo "   Command: $COMMAND"
    echo "   Output: $OUTPUT"
fi

exit 0
