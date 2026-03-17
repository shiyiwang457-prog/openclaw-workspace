#!/bin/bash
# 小红书运营 Skill 安装脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="xiaohongshu-ops"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

install_openclaw() {
    log_step "Installing for OpenClaw..."
    
    OPENCLAW_DIR="${HOME}/.openclaw"
    SKILLS_DIR="${OPENCLAW_DIR}/skills"
    
    if [ ! -d "$OPENCLAW_DIR" ]; then
        log_error "OpenClaw directory not found at ${OPENCLAW_DIR}"
        log_info "Please install OpenClaw first"
        exit 1
    fi
    
    mkdir -p "${SKILLS_DIR}"
    
    TARGET_DIR="${SKILLS_DIR}/${SKILL_NAME}"
    
    if [ -d "$TARGET_DIR" ]; then
        log_warn "Skill already exists at ${TARGET_DIR}"
        read -p "Overwrite? (y/N) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf "$TARGET_DIR"
        else
            log_info "Skipping installation"
            return
        fi
    fi
    
    cp -r "${SCRIPT_DIR}" "$TARGET_DIR"
    log_info "Skill installed to ${TARGET_DIR}"
    
    # Clean up install script from target
    rm -f "${TARGET_DIR}/install.sh"
    
    log_info "安装完成！"
    echo ""
    echo "使用方法："
    echo "  1. 确保小红书账号已登录"
    echo "  2. 使用 OpenClaw 发送指令，例如："
    echo "     - '帮我发布一篇关于XX的小红书笔记'"
    echo "     - '帮我检查小红书最新评论并回复'"
    echo "     - '帮我复刻爆款笔记 <URL>'"
    echo ""
    echo "注意："
    echo "  - 首次使用需要扫码登录小红书"
    echo "  - 默认使用 openclaw browser profile"
}

install_claude_code() {
    log_step "Installing for Claude Code..."
    
    PROJECT_DIR="${PWD}"
    SKILLS_DIR="${PROJECT_DIR}/skills"
    
    mkdir -p "${SKILLS_DIR}"
    
    TARGET_DIR="${SKILLS_DIR}/${SKILL_NAME}"
    
    if [ -d "$TARGET_DIR" ]; then
        log_warn "Skill already exists at ${TARGET_DIR}"
        read -p "Overwrite? (y/N) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf "$TARGET_DIR"
        else
            log_info "Skipping installation"
            return
        fi
    fi
    
    cp -r "${SCRIPT_DIR}" "$TARGET_DIR"
    rm -f "${TARGET_DIR}/install.sh"
    
    log_info "Skill installed to ${TARGET_DIR}"
    log_warn "Claude Code 不完全支持小红书自动化，建议使用 OpenClaw"
}

show_help() {
    cat << EOF
小红书运营 Skill 安装脚本

Usage: $0 [TARGET]

Targets:
  openclaw      Install for OpenClaw (recommended)
  claude-code   Install for Claude Code
  help          Show this help message

If no target is specified, you will be prompted to choose.

Examples:
  $0 openclaw
  $0 claude-code

EOF
}

# Main
main() {
    echo "🦞 小红书运营 Skill 安装器"
    echo ""
    
    TARGET="${1:-}"
    
    # Show help if requested
    if [ "$TARGET" = "help" ] || [ "$TARGET" = "--help" ] || [ "$TARGET" = "-h" ]; then
        show_help
        exit 0
    fi
    
    # If no target specified, prompt user
    if [ -z "$TARGET" ]; then
        echo "选择安装目标："
        echo "  1) OpenClaw (推荐)"
        echo "  2) Claude Code"
        echo "  3) 帮助"
        read -p "Enter choice (1-3): " choice
        
        case $choice in
            1) TARGET="openclaw" ;;
            2) TARGET="claude-code" ;;
            3) show_help; exit 0 ;;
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
        *)
            log_error "Unknown target: $TARGET"
            show_help
            exit 1
            ;;
    esac
}

main "$@"
