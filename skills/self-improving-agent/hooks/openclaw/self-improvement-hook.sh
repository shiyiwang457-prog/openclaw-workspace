#!/bin/bash
# OpenClaw Hook: Self-Improvement Reminder
# This hook reminds the agent to review learnings at session start

# Source: self-improving-agent skill
# Install: Copy to ~/.openclaw/hooks/self-improvement/

WORKSPACE_LEARNINGS="$HOME/.openclaw/workspace/.learnings"

if [ -d "$WORKSPACE_LEARNINGS" ]; then
    PENDING_COUNT=$(grep -h "Status\*\*: pending" "$WORKSPACE_LEARNINGS"/*.md 2>/dev/null | wc -l | tr -d ' ')
    
    if [ "$PENDING_COUNT" -gt 0 ]; then
        echo "📚 Self-Improvement: $PENDING_COUNT pending items in ~/.openclaw/workspace/.learnings/"
    fi
fi

exit 0
