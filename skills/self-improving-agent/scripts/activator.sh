#!/bin/bash
# Self-Improvement Skill Activator
# Reminds the agent to evaluate learnings after tasks

# Check if .learnings directory exists
if [ ! -d ".learnings" ]; then
    exit 0
fi

# Count pending items
PENDING_COUNT=$(grep -h "Status\*\*: pending" .learnings/*.md 2>/dev/null | wc -l | tr -d ' ')

if [ "$PENDING_COUNT" -gt 0 ]; then
    echo "📚 Self-Improvement Reminder: There are $PENDING_COUNT pending learnings/errors to review."
    echo "   Consider reviewing before starting new tasks."
    echo "   Quick check: grep -h 'Status\*\*: pending' .learnings/*.md"
fi

exit 0
