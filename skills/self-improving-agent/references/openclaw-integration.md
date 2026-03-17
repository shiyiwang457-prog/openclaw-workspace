# OpenClaw Integration Guide

This document describes how to integrate the self-improving-agent skill with OpenClaw.

## Overview

OpenClaw uses a workspace-based architecture where skills are injected into every session. The self-improving-agent skill integrates with this architecture to provide continuous learning capabilities.

## Workspace Structure

```
~/.openclaw/workspace/
├── AGENTS.md              # Multi-agent workflows
├── SOUL.md                # Behavioral guidelines
├── TOOLS.md               # Tool capabilities
├── MEMORY.md              # Session memory
├── memory/                # Daily memory files
│   └── YYYY-MM-DD.md
└── .learnings/            # Self-improvement logs
    ├── LEARNINGS.md
    ├── ERRORS.md
    └── FEATURE_REQUESTS.md
```

## Installation

### Via ClawdHub (Recommended)

```bash
clawdhub install self-improving-agent
```

### Manual Installation

```bash
# Clone the skill repository
git clone https://github.com/peterskoett/self-improving-agent.git \
  ~/.openclaw/skills/self-improving-agent

# Create learning files directory
mkdir -p ~/.openclaw/workspace/.learnings

# Copy templates
cp ~/.openclaw/skills/self-improving-agent/assets/*.md \
  ~/.openclaw/workspace/.learnings/
```

## Enabling Hooks

Hooks provide automatic reminders without manual intervention.

### Enable Self-Improvement Hook

```bash
# Copy hook to OpenClaw hooks directory
cp -r ~/.openclaw/skills/self-improving-agent/hooks/openclaw \
  ~/.openclaw/hooks/self-improvement

# Enable the hook
openclaw hooks enable self-improvement
```

## Inter-Session Communication

OpenClaw provides built-in tools for sharing learnings:

### sessions_list
View active and recent sessions.

### sessions_history
Read another session's transcript to discover learnings.

### sessions_send
Send a learning or message to another session.

```bash
openclaw sessions send <session-id> "Found a fix for the database connection issue"
```

### sessions_spawn
Spawn a sub-agent for background work.

```bash
openclaw sessions spawn --task "Review and categorize all pending learnings"
```

## Promotion Workflow

When learnings prove broadly applicable, promote them to workspace files:

| Learning Type | Target File | Command |
|---------------|-------------|---------|
| Behavioral patterns | `SOUL.md` | Edit directly |
| Workflow improvements | `AGENTS.md` | Edit directly |
| Tool gotchas | `TOOLS.md` | Edit directly |

Example promotion to SOUL.md:

```markdown
## Communication Style

- Be concise and direct
- Avoid unnecessary disclaimers
- Use examples for complex concepts
```

## Best Practices

1. **Review learnings weekly** - Set aside time to process pending items
2. **Promote early and often** - Don't let valuable learnings sit in pending state
3. **Use inter-session messaging** - Share critical learnings across active sessions
4. **Link related entries** - Build a knowledge graph with See Also references
5. **Extract skills** - Convert recurring patterns into reusable skills

## Troubleshooting

### Hook Not Triggering

Check hook status:
```bash
openclaw hooks list
```

Ensure the hook is enabled:
```bash
openclaw hooks enable self-improvement
```

### Learnings Not Found

Verify the directory exists:
```bash
ls -la ~/.openclaw/workspace/.learnings/
```

If missing, create it:
```bash
mkdir -p ~/.openclaw/workspace/.learnings
```

## Configuration

No additional configuration is required. The skill uses OpenClaw's built-in workspace and session management.

## Updates

To update the skill:

```bash
# Via ClawdHub
clawdhub update self-improving-agent

# Manual
cd ~/.openclaw/skills/self-improving-agent
git pull
```
