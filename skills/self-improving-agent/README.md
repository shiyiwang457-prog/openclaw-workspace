# Self-Improving Agent Skill

A skill for OpenClaw and other AI agents that enables continuous improvement through structured learning logs.

## Overview

This skill captures learnings, errors, and user corrections as structured markdown entries to enable continuous improvement. It helps agents:

- Learn from mistakes and avoid repeating them
- Remember user preferences and project conventions
- Build a knowledge base over time
- Extract reusable skills from recurring patterns

## Quick Start

### OpenClaw Installation

```bash
# Via ClawdHub (recommended)
clawdhub install self-improving-agent

# Manual installation
cp -r self-improving-agent ~/.openclaw/skills/
```

### Generic Agent Setup

```bash
# Create learnings directory in your project
mkdir -p .learnings

# Copy templates
cp self-improving-agent/assets/*.md .learnings/
```

## File Structure

```
self-improving-agent/
├── SKILL.md                          # Main skill definition
├── README.md                         # This file
├── assets/                           # Template files
│   ├── LEARNINGS.md                  # Template for learnings log
│   ├── ERRORS.md                     # Template for errors log
│   ├── FEATURE_REQUESTS.md           # Template for feature requests
│   └── SKILL-TEMPLATE.md             # Template for extracting new skills
├── scripts/                          # Helper scripts
│   ├── activator.sh                  # Hook script to remind about pending learnings
│   ├── error-detector.sh             # Hook script to detect errors
│   └── extract-skill.sh              # Script to extract learnings into skills
├── hooks/                            # Agent hooks
│   └── openclaw/
│       └── self-improvement-hook.sh  # OpenClaw-specific hook
└── references/                       # Documentation
    ├── openclaw-integration.md       # OpenClaw integration guide
    └── hooks-setup.md                # Hook setup guide
```

## Usage

### When to Log

| Trigger | Log To |
|---------|--------|
| Command fails | `.learnings/ERRORS.md` |
| User corrects you | `.learnings/LEARNINGS.md` |
| User requests new feature | `.learnings/FEATURE_REQUESTS.md` |
| Discover better approach | `.learnings/LEARNINGS.md` |

### ID Format

All entries use the format: `TYPE-YYYYMMDD-XXX`

- `TYPE`: `LRN` (learning), `ERR` (error), `FEAT` (feature)
- `YYYYMMDD`: Date
- `XXX`: Sequential number

Examples: `LRN-20250115-001`, `ERR-20250115-A3F`

### Promoting Learnings

When a learning is broadly applicable, promote it to:

- `CLAUDE.md` - Project facts for Claude
- `AGENTS.md` - Agent workflows
- `SOUL.md` - Behavioral guidelines (OpenClaw)
- `TOOLS.md` - Tool capabilities (OpenClaw)

## Documentation

- [OpenClaw Integration](references/openclaw-integration.md)
- [Hooks Setup](references/hooks-setup.md)

## License

MIT

## Author

Peter Skøtt Pedersen (pskoett)
