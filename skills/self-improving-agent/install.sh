#!/bin/bash
# Self-Improving Agent Skill Installer
# Supports: OpenClaw, Claude Code, Codex, Generic

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="self-improving-agent"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

install_openclaw() {
    log_info "Installing for OpenClaw..."
    
    OPENCLAW_DIR="${HOME}/.openclaw"
    SKILLS_DIR="${OPENCLAW_DIR}/skills"
    WORKSPACE_DIR="${OPENCLAW_DIR}/workspace"
    LEARNINGS_DIR="${WORKSPACE_DIR}/.learnings"
    
    # Create directories
    mkdir -p "${SKILLS_DIR}"
    mkdir -p "${LEARNINGS_DIR}"
    
    # Copy skill
    if [ -d "${SKILLS_DIR}/${SKILL_NAME}" ]; then
        log_warn "Skill already exists at ${SKILLS_DIR}/${SKILL_NAME}"
        read -p "Overwrite? (y/N) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf "${SKILLS_DIR}/${SKILL_NAME}"
        else
            log_info "Skipping skill installation"
            return
        fi
    fi
    
    cp -r "${SCRIPT_DIR}" "${SKILLS_DIR}/${SKILL_NAME}"
    log_info "Skill installed to ${SKILLS_DIR}/${SKILL_NAME}"
    
    # Copy templates
    cp "${SCRIPT_DIR}/assets/LEARNINGS.md" "${LEARNINGS_DIR}/"
    cp "${SCRIPT_DIR}/assets/ERRORS.md" "${LEARNINGS_DIR}/"
    cp "${SCRIPT_DIR}/assets/FEATURE_REQUESTS.md" "${LEARNINGS_DIR}/"
    log_info "Learning templates copied to ${LEARNINGS_DIR}"
    
    # Ask about hooks
    read -p "Enable OpenClaw hooks for automatic reminders? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        HOOKS_DIR="${OPENCLAW_DIR}/hooks/self-improvement"
        mkdir -p "${HOOKS_DIR}"
        cp "${SCRIPT_DIR}/hooks/openclaw/self-improvement-hook.sh" "${HOOKS_DIR}/"
        chmod +x "${HOOKS_DIR}/self-improvement-hook.sh"
        log_info "Hooks installed to ${HOOKS_DIR}"
        log_info "Run 'openclaw hooks enable self-improvement' to activate"
    fi
    
    log_info "OpenClaw installation complete!"
}

install_claude_code() {
    log_info "Installing for Claude Code..."
    
    PROJECT_DIR="${PWD}"
    SKILLS_DIR="${PROJECT_DIR}/skills"
    LEARNINGS_DIR="${PROJECT_DIR}/.learnings"
    CLAUDE_DIR="${PROJECT_DIR}/.claude"
    
    # Create directories
    mkdir -p "${SKILLS_DIR}/${SKILL_NAME}/scripts"
    mkdir -p "${LEARNINGS_DIR}"
    mkdir -p "${CLAUDE_DIR}"
    
    # Copy skill files
    cp "${SCRIPT_DIR}/SKILL.md" "${SKILLS_DIR}/${SKILL_NAME}/"
    cp "${SCRIPT_DIR}/scripts/"*.sh "${SKILLS_DIR}/${SKILL_NAME}/scripts/"
    chmod +x "${SKILLS_DIR}/${SKILL_NAME}/scripts/"*.sh
    
    # Copy templates
    cp "${SCRIPT_DIR}/assets/LEARNINGS.md" "${LEARNINGS_DIR}/"
    cp "${SCRIPT_DIR}/assets/ERRORS.md" "${LEARNINGS_DIR}/"
    cp "${SCRIPT_DIR}/assets/FEATURE_REQUESTS.md" "${LEARNINGS_DIR}/"
    
    log_info "Skill files copied to ${SKILLS_DIR}/${SKILL_NAME}"
    log_info "Learning templates copied to ${LEARNINGS_DIR}"
    
    # Create settings.json if it doesn't exist
    SETTINGS_FILE="${CLAUDE_DIR}/settings.json"
    if [ ! -f "$SETTINGS_FILE" ]; then
        cat > "$SETTINGS_FILE" << 'EOF'
{
  "hooks": {
    "UserPromptSubmit": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "./skills/self-improving-agent/scripts/activator.sh"
      }]
    }]
  }
}
EOF
        log_info "Created ${SETTINGS_FILE} with hooks configuration"
    else
        log_warn "${SETTINGS_FILE} already exists"
        log_info "Add hooks manually following references/hooks-setup.md"
    fi
    
    log_info "Claude Code installation complete!"
}

install_generic() {
    log_info "Installing for generic agent..."
    
    PROJECT_DIR="${PWD}"
    LEARNINGS_DIR="${PROJECT_DIR}/.learnings"
    
    # Create directory
    mkdir -p "${LEARNINGS_DIR}"
    
    # Copy templates
    cp "${SCRIPT_DIR}/assets/LEARNINGS.md" "${LEARNINGS_DIR}/"
    cp "${SCRIPT_DIR}/assets/ERRORS.md" "${LEARNINGS_DIR}/"
    cp "${SCRIPT_DIR}/assets/FEATURE_REQUESTS.md" "${LEARNINGS_DIR}/"
    
    log_info "Learning templates copied to ${LEARNINGS_DIR}"
    log_info "Generic installation complete!"
    log_info ""
    log_info "Next steps:"
    log_info "1. Copy SKILL.md content to your agent's context"
    log_info "2. Reference .learnings/ in your AGENTS.md or CLAUDE.md"
    log_info "3. Start logging learnings!"
}

show_help() {
    cat << EOF
Self-Improving Agent Skill Installer

Usage: $0 [TARGET]

Targets:
  openclaw      Install for OpenClaw (system-wide)
  claude-code   Install for Claude Code (current project)
  codex         Install for Codex CLI (current project)
  generic       Install for generic agent (current project)
  help          Show this help message

If no target is specified, you will be prompted to choose.

Examples:
  $0 openclaw
  $0 claude-code
  $0 generic

EOF
}

# Main
main() {
    TARGET="${1:-}"
    
    # Show help if requested
    if [ "$TARGET" = "help" ] || [ "$TARGET" = "--help" ] || [ "$TARGET" = "-h" ]; then
        show_help
        exit 0
    fi
    
    # If no target specified, prompt user
    if [ -z "$TARGET" ]; then
        echo "Select installation target:"
        echo "  1) OpenClaw (system-wide)"
        echo "  2) Claude Code (current project)"
        echo "  3) Codex CLI (current project)"
        echo "  4) Generic agent (current project)"
        echo "  5) Help"
        read -p "Enter choice (1-5): " choice
        
        case $choice in
            1) TARGET="openclaw" ;;
            2) TARGET="claude-code" ;;
            3) TARGET="codex" ;;
            4) TARGET="generic" ;;
            5) show_help; exit 0 ;;
            *) log_error "Invalid choice"; exit 1 ;;
        esac
    fi
    
    case "$TARGET" in
        openclaw)
            install_openclaw
            ;;
        claude-code|claude)
            install_claude_code
            ;;
        codex)
            install_claude_code  # Same setup as Claude Code
            ;;
        generic)
            install_generic
            ;;
        *)
            log_error "Unknown target: $TARGET"
            show_help
            exit 1
            ;;
    esac
    
    echo ""
    log_info "Installation complete!"
}

main "$@"
