#!/bin/bash

# =============================================================================
# AI 产品开发工作流脚本
# 串联 PM Agent → Dev Agent → QA Agent
# =============================================================================

set -e  # 遇到错误立即退出

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
PROJECT_NAME="${1:-ai-project}"
USER_REQUIREMENT="${2:-做一个简单的 Todo List 应用，支持添加、删除、标记完成}"
WORKSPACE_DIR="$HOME/ai-workspace/$PROJECT_NAME"
PRD_FILE="$WORKSPACE_DIR/prd.md"
CODE_DIR="$WORKSPACE_DIR/code"
TEST_REPORT="$WORKSPACE_DIR/test-report.md"

# 选择 Agent (codex/claude/kimi)
PM_AGENT="claude"
DEV_AGENT="codex"
QA_AGENT="claude"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  AI 产品开发工作流${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}项目:${NC} $PROJECT_NAME"
echo -e "${YELLOW}需求:${NC} $USER_REQUIREMENT"
echo -e "${YELLOW}工作目录:${NC} $WORKSPACE_DIR"
echo ""

# 创建工作目录
mkdir -p "$WORKSPACE_DIR" "$CODE_DIR"

# =============================================================================
# Step 1: 产品经理 Agent - 生成 PRD
# =============================================================================
echo -e "${GREEN}[Step 1/3] 启动产品经理 Agent...${NC}"

PM_PROMPT="
# Role
你是一位经验丰富的互联网产品经理，擅长将用户需求转化为清晰的产品需求文档(PRD)。

# Task
分析以下用户需求，输出结构化的 PRD 文档：

用户需求：$USER_REQUIREMENT

# Output Format
使用 Markdown 格式输出 PRD，必须包含：
1. 产品背景与目标
2. 用户故事 (User Stories)  
3. 功能需求清单 (Feature List)，用表格形式，包含优先级(P0/P1/P2)
4. 非功能需求
5. 验收标准 (Acceptance Criteria)
6. 技术约束/依赖

要求：
- 不要过度设计，聚焦 MVP
- 每个功能必须有明确的验收标准
- 考虑技术可行性

直接输出 PRD 内容，不要有多余解释。
"

echo -e "${YELLOW}正在生成 PRD...${NC}"
acpx $PM_AGENT -s "${PROJECT_NAME}-pm" exec "$PM_PROMPT" > "$PRD_FILE"

echo -e "${GREEN}✓ PRD 已生成: $PRD_FILE${NC}"
echo ""
echo -e "${YELLOW}PRD 预览 (前20行):${NC}"
head -20 "$PRD_FILE"
echo ""

# 人工确认
echo -e "${YELLOW}请审核 PRD，确认后按 Enter 继续，或 Ctrl+C 退出...${NC}"
read -r

# =============================================================================
# Step 2: 开发 Agent - 根据 PRD 写代码
# =============================================================================
echo -e "${GREEN}[Step 2/3] 启动开发 Agent...${NC}"

PRD_CONTENT=$(cat "$PRD_FILE")

DEV_PROMPT="
# Role
你是一位全栈开发工程师，擅长根据 PRD 实现高质量、可维护的代码。

# Task
根据以下 PRD 开发完整的可运行代码。

# PRD 文档
$PRD_CONTENT

# Requirements
1. 先输出简要技术方案（技术栈、架构、关键数据模型）
2. 编写完整可运行的代码
3. 代码必须有适当注释
4. 遵循最佳实践（可读性、可测试性）
5. 不要引入不必要的依赖

# Output Format
按以下结构输出：

## 技术方案
[简要描述]

## 文件清单
- 文件1: 作用
- 文件2: 作用

## 代码
\`\`\`[语言]
[文件1完整代码]
\`\`\`

\`\`\`[语言]
[文件2完整代码]
\`\`\`

直接输出，不要有多余解释。
"

echo -e "${YELLOW}正在开发代码...${NC}"
acpx $DEV_AGENT -s "${PROJECT_NAME}-dev" exec "$DEV_PROMPT" > "$CODE_DIR/raw-output.md"

echo -e "${GREEN}✓ 代码已生成: $CODE_DIR/raw-output.md${NC}"
echo ""

# 提取代码文件（简化版，实际可能需要更复杂的解析）
echo -e "${YELLOW}代码预览 (前30行):${NC}"
head -30 "$CODE_DIR/raw-output.md"
echo ""

# 人工确认
echo -e "${YELLOW}请审核代码，确认后按 Enter 继续测试，或 Ctrl+C 退出...${NC}"
read -r

# =============================================================================
# Step 3: 测试 Agent - 测试代码
# =============================================================================
echo -e "${GREEN}[Step 3/3] 启动测试 Agent...${NC}"

CODE_CONTENT=$(cat "$CODE_DIR/raw-output.md")

QA_PROMPT="
# Role
你是一位严谨的测试工程师，擅长设计测试用例、发现边界问题。

# Task
根据以下 PRD 和代码，设计并执行测试。

# PRD
$PRD_CONTENT

# 代码
$CODE_CONTENT

# Requirements
1. 分析测试范围和风险点
2. 设计测试用例（正向/反向/边界），用表格形式
3. 如果可能，编写并运行自动化测试代码
4. 输出测试报告，包含：
   - 测试用例清单
   - 执行结果（通过/失败）
   - 发现的 Bug 列表（如有）
   - 测试结论

# Output Format
使用 Markdown 格式输出完整测试报告。
"

echo -e "${YELLOW}正在执行测试...${NC}"
acpx $QA_AGENT -s "${PROJECT_NAME}-qa" exec "$QA_PROMPT" > "$TEST_REPORT"

echo -e "${GREEN}✓ 测试报告已生成: $TEST_REPORT${NC}"
echo ""
echo -e "${YELLOW}测试报告预览 (前30行):${NC}"
head -30 "$TEST_REPORT"
echo ""

# =============================================================================
# 完成
# =============================================================================
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}  工作流完成！${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}输出文件:${NC}"
echo "  PRD:        $PRD_FILE"
echo "  代码:       $CODE_DIR/raw-output.md"
echo "  测试报告:   $TEST_REPORT"
echo ""
echo -e "${YELLOW}会话记录:${NC}"
acpx sessions list | grep "$PROJECT_NAME" || true
echo ""
echo -e "${YELLOW}提示: 使用以下命令查看详细历史:${NC}"
echo "  acpx $PM_AGENT sessions history ${PROJECT_NAME}-pm"
echo "  acpx $DEV_AGENT sessions history ${PROJECT_NAME}-dev"
echo "  acpx $QA_AGENT sessions history ${PROJECT_NAME}-qa"
