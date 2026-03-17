# Hooks Setup Guide

This document describes how to set up agent hooks for the self-improving-agent skill.

## What Are Hooks?

Hooks are automatic triggers that execute scripts at specific points during agent interaction. They enable the self-improving-agent skill to:

- Remind you to log learnings after tasks
- Automatically detect errors
- Prompt for learning extraction when appropriate

## Supported Agents

### Claude Code

Hooks are configured in `.claude/settings.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "./skills/self-improvement/scripts/activator.sh"
      }]
    }],
    "PostToolUse": [{
      "matcher": "Bash",
      "hooks": [{
        "type": "command",
        "command": "./skills/self-improvement/scripts/error-detector.sh"
      }]
    }]
  }
}
```

Hook Types:
- `UserPromptSubmit` - Triggered when user submits a prompt
- `PostToolUse` - Triggered after a tool is used
- `PostToolUse:matcher` - Filters which tools trigger the hook

### Codex CLI

Configuration is similar to Claude Code, but in `.codex/settings.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "./skills/self-improvement/scripts/activator.sh"
      }]
    }]
  }
}
```

### OpenClaw

OpenClaw uses a different hook system. See `openclaw-integration.md` for details.

### GitHub Copilot

Copilot does not support hooks. Use manual reminders instead:

```markdown
## Self-Improvement Reminder
After solving non-obvious issues, log to `.learnings/` using the self-improvement skill format.
```

## Available Scripts

### activator.sh

**Purpose**: Reminds to evaluate learnings after tasks
**Hook Type**: `UserPromptSubmit`
**Overhead**: ~50-100 tokens per prompt

**Behavior**:
- Checks for pending learnings in `.learnings/`
- Displays count if pending items exist
- Silent if no pending items

### error-detector.sh

**Purpose**: Triggers on command errors
**Hook Type**: `PostToolUse` (Bash matcher)
**Overhead**: Minimal (only on error)

**Behavior**:
- Monitors Bash tool exit codes
- Suggests logging on non-zero exit
- Provides context for error entry

## Installation

### Project-Level Setup

1. Copy scripts to your project:
```bash
mkdir -p ./skills/self-improvement/scripts
cp /path/to/self-improving-agent/scripts/* ./skills/self-improvement/scripts/
chmod +x ./skills/self-improvement/scripts/*.sh
```

2. Create agent settings file:
```bash
mkdir -p .claude  # or .codex
cat > .claude/settings.json << 'EOF'
{
  "hooks": {
    "UserPromptSubmit": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "./skills/self-improvement/scripts/activator.sh"
      }]
    }]
  }
}
EOF
```

3. Commit to repository (optional but recommended):
```bash
git add .claude/settings.json skills/
git commit -m "Add self-improvement hooks"
```

### Global Setup (Claude Code)

For system-wide hooks:

```bash
mkdir -p ~/.claude
cat > ~/.claude/settings.json << 'EOF'
{
  "hooks": {
    "UserPromptSubmit": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "$HOME/.claude/hooks/self-improvement-activator.sh"
      }]
    }]
  }
}
EOF
```

## Troubleshooting

### Hook Not Executing

1. Check settings file syntax:
```bash
python3 -m json.tool .claude/settings.json
```

2. Verify script permissions:
```bash
ls -la ./skills/self-improvement/scripts/
```

3. Test script manually:
```bash
./skills/self-improvement/scripts/activator.sh
echo "Exit code: $?"
```

### Performance Impact

If hooks cause noticeable delays:

1. Disable error detection (keeps activator):
```json
{
  "hooks": {
    "UserPromptSubmit": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "./skills/self-improvement/scripts/activator.sh"
      }]
    }]
  }
}
```

2. Or disable hooks entirely and use manual reminders:
```markdown
## Self-Improvement Checklist
- [ ] Log any errors to `.learnings/ERRORS.md`
- [ ] Log corrections to `.learnings/LEARNINGS.md`
- [ ] Review pending learnings
```

### Script Path Issues

If the agent can't find scripts:

1. Use absolute paths:
```json
{
  "type": "command",
  "command": "/absolute/path/to/activator.sh"
}
```

2. Or ensure scripts are committed to the repository

## Security Considerations

- Hooks execute with the same permissions as the agent
- Review all hook scripts before enabling
- Don't enable hooks from untrusted sources
- Consider using `command -v` checks in scripts

## Custom Hooks

You can create custom hooks following this template:

```bash
#!/bin/bash
# Custom hook for [purpose]

# Your logic here
# Exit 0 for success (continues normally)
# Exit non-zero to potentially halt (agent-dependent)

exit 0
```

Register in settings.json:
```json
{
  "hooks": {
    "UserPromptSubmit": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "./path/to/custom-hook.sh"
      }]
    }]
  }
}
```
