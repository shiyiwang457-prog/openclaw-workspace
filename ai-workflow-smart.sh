#!/bin/bash

# =============================================================================
# AI 产品开发工作流脚本 (带学习机制简化版)
# 用本地文件系统替代 OpenViking
# =============================================================================

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 配置
PROJECT_NAME="${1:-ai-project}"
USER_REQUIREMENT="${2:-做一个简单的 Todo List 应用，支持添加、删除、标记完成}"
WORKSPACE_BASE="$HOME/ai-workspace"
PROJECT_DIR="$WORKSPACE_BASE/$PROJECT_NAME"
MEMORY_DIR="$WORKSPACE_BASE/.memory"

# Agent 选择
PM_AGENT="claude"
DEV_AGENT="codex"
QA_AGENT="claude"

# 确保 PATH 包含本地 npm
export PATH="$HOME/.npm-global/bin:$PATH"

# =============================================================================
# 记忆管理函数
# =============================================================================

init_memory() {
    mkdir -p "$MEMORY_DIR"/{lessons,standards,projects}
    
    # 创建默认团队规范（如果不存在）
    if [[ ! -f "$MEMORY_DIR/standards/tech-stack.md" ]]; then
        cat > "$MEMORY_DIR/standards/tech-stack.md" << 'EOF'
# 团队技术栈规范

## 前端
- 框架: React + TypeScript
- 状态管理: Zustand 或 React Context
- UI库: 优先使用 Tailwind CSS

## 后端
- 语言: Node.js + TypeScript
- 框架: Express 或 Fastify
- 数据库: PostgreSQL (关系型) 或 Redis (缓存)

## 代码规范
- 所有代码必须用 TypeScript
- API 必须做参数校验 (zod)
- 错误处理必须统一格式
- 敏感操作必须日志记录
EOF
    fi
    
    # 创建默认PM教训（如果不存在）
    if [[ ! -f "$MEMORY_DIR/lessons/pm-common.md" ]]; then
        cat > "$MEMORY_DIR/lessons/pm-common.md" << 'EOF'
# 产品经理常见教训

## 需求理解偏差

### 1. "分类"歧义
- **问题**: 用户说"分类"，可能指标签系统或文件夹层级
- **解决**: 必须澄清：是多标签还是单分类？

### 2. "简单"的误解
- **问题**: 用户说"简单做"，但每个人标准不同
- **解决**: 列出功能清单让用户确认优先级

### 3. 权限相关
- **问题**: 容易遗漏权限设计（谁可以看/编辑）
- **解决**: 每个功能都问：需要登录吗？需要权限控制吗？
EOF
    fi
    
    # 创建默认QA教训（如果不存在）
    if [[ ! -f "$MEMORY_DIR/lessons/qa-common.md" ]]; then
        cat > "$MEMORY_DIR/lessons/qa-common.md" << 'EOF'
# 测试常见遗漏

## 必测场景
1. 空状态（无数据时）
2. 边界值（最大值、最小值）
3. 并发操作（多用户同时操作）
4. 网络异常（断网、超时）
5. 权限边界（越权访问）

## 常见Bug类型
- 未处理异步错误
- 未做输入校验
- 状态不一致
- 内存泄漏
EOF
    fi
}

load_memory_for_agent() {
    local agent_type=$1
    local memory_content=""
    
    case $agent_type in
        pm)
            memory_content+="\n## 历史教训\n"
            memory_content+=$(cat "$MEMORY_DIR/lessons/pm-common.md" 2>/dev/null || echo "暂无")
            ;;
        dev)
            memory_content+="\n## 团队规范\n"
            memory_content+=$(cat "$MEMORY_DIR/standards/tech-stack.md" 2>/dev/null || echo "暂无")
            memory_content+="\n## 常见错误避免\n"
            memory_content+=$(cat "$MEMORY_DIR/lessons/dev-common.md" 2>/dev/null || echo "暂无")
            ;;
        qa)
            memory_content+="\n## 测试经验\n"
            memory_content+=$(cat "$MEMORY_DIR/lessons/qa-common.md" 2>/dev/null || echo "暂无")
            ;;
    esac
    
    echo "$memory_content"
}

save_lesson() {
    local agent_type=$1
    local title=$2
    local content=$3
    local lesson_file="$MEMORY_DIR/lessons/${agent_type}-learned.md"
    
    echo "" >> "$lesson_file"
    echo "## $(date '+%Y-%m-%d %H:%M') - $title" >> "$lesson_file"
    echo "$content" >> "$lesson_file"
    
    echo -e "${GREEN}✓ 已保存到记忆: $lesson_file${NC}"
}

# =============================================================================
# 主流程
# =============================================================================

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  AI 产品开发工作流 (带学习机制)${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}项目:${NC} $PROJECT_NAME"
echo -e "${YELLOW}需求:${NC} $USER_REQUIREMENT"
echo -e "${YELLOW}工作目录:${NC} $PROJECT_DIR"
echo ""

# 初始化
init_memory
mkdir -p "$PROJECT_DIR"/{prd,code,tests}

# =============================================================================
# Step 1: 产品经理 Agent
# =============================================================================
echo -e "${GREEN}[Step 1/3] 启动产品经理 Agent...${NC}"

PM_MEMORY=$(load_memory_for_agent pm)

PM_PROMPT="你是经验丰富的产品经理。

历史教训：
$PM_MEMORY

任务：分析以下需求，输出PRD。
需求：$USER_REQUIREMENT

输出格式：
1. 产品背景与目标
2. 用户故事
3. 功能需求表格（含P0/P1/P2优先级）
4. 验收标准
5. 技术约束

要求：
- 聚焦MVP，不过度设计
- 每个功能必须有明确验收标准
- 遇到歧义词汇必须澄清

直接输出PRD，不要多余解释。"

echo -e "${YELLOW}正在生成 PRD...${NC}"
acpx $PM_AGENT -s "${PROJECT_NAME}-pm" exec "$PM_PROMPT" > "$PROJECT_DIR/prd/v1.md"

echo -e "${GREEN}✓ PRD 已生成${NC}"
cat "$PROJECT_DIR/prd/v1.md"
echo ""

# 人工确认
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}请审核 PRD${NC}"
echo -e "1. 如果正确，直接按 Enter 继续"
echo -e "2. 如果有错误，输入纠正内容，我会保存到记忆"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
read -r pm_feedback

if [[ -n "$pm_feedback" ]]; then
    save_lesson "pm" "$PROJECT_NAME 需求理解修正" "$pm_feedback"
    # 重新生成
    PM_PROMPT="$PM_PROMPT

用户纠正：$pm_feedback

请根据纠正重新生成PRD。"
    acpx $PM_AGENT -s "${PROJECT_NAME}-pm" exec "$PM_PROMPT" > "$PROJECT_DIR/prd/v2.md"
    echo -e "${GREEN}✓ PRD 已更新${NC}"
    PRD_FILE="$PROJECT_DIR/prd/v2.md"
else
    PRD_FILE="$PROJECT_DIR/prd/v1.md"
fi

# =============================================================================
# Step 2: 开发 Agent
# =============================================================================
echo -e "${GREEN}[Step 2/3] 启动开发 Agent...${NC}"

DEV_MEMORY=$(load_memory_for_agent dev)
PRD_CONTENT=$(cat "$PRD_FILE")

DEV_PROMPT="你是全栈开发工程师。

团队规范：
$DEV_MEMORY

PRD：
$PRD_CONTENT

任务：
1. 输出简要技术方案
2. 编写完整可运行代码
3. 代码必须有注释

要求：
- 严格遵循团队技术栈
- 所有API必须参数校验
- 错误处理必须统一

输出格式：
## 技术方案
...

## 代码
\`\`\`typescript
// 文件路径
代码
\`\`\`"

echo -e "${YELLOW}正在开发代码...${NC}"
acpx $DEV_AGENT -s "${PROJECT_NAME}-dev" exec "$DEV_PROMPT" > "$PROJECT_DIR/code/raw.md"

echo -e "${GREEN}✓ 代码已生成${NC}"
head -50 "$PROJECT_DIR/code/raw.md"
echo ""

# 人工确认
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}请审核代码${NC}"
echo -e "1. 如果正确，直接按 Enter 继续"
echo -e "2. 如果有问题，输入纠正内容"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
read -r dev_feedback

if [[ -n "$dev_feedback" ]]; then
    save_lesson "dev" "$PROJECT_NAME 代码问题" "$dev_feedback"
fi

# =============================================================================
# Step 3: 测试 Agent
# =============================================================================
echo -e "${GREEN}[Step 3/3] 启动测试 Agent...${NC}"

QA_MEMORY=$(load_memory_for_agent qa)
CODE_CONTENT=$(cat "$PROJECT_DIR/code/raw.md")

QA_PROMPT="你是测试工程师。

测试经验：
$QA_MEMORY

PRD：
$PRD_CONTENT

代码：
$CODE_CONTENT

任务：
1. 设计测试用例表格
2. 指出潜在Bug
3. 输出测试报告

要求：
- 覆盖正常/异常/边界场景
- 必须测试并发和空状态
- Bug报告必须可复现

输出格式：
## 测试用例
| ID | 场景 | 步骤 | 预期 | 优先级 |

## Bug列表
| 严重程度 | 描述 | 复现步骤 |

## 测试结论"

echo -e "${YELLOW}正在执行测试...${NC}"
acpx $QA_AGENT -s "${PROJECT_NAME}-qa" exec "$QA_PROMPT" > "$PROJECT_DIR/tests/report.md"

echo -e "${GREEN}✓ 测试报告已生成${NC}"
cat "$PROJECT_DIR/tests/report.md"

# =============================================================================
# 完成
# =============================================================================
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}  工作流完成！${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}输出文件:${NC}"
echo "  PRD:      $PRD_FILE"
echo "  代码:     $PROJECT_DIR/code/raw.md"
echo "  测试:     $PROJECT_DIR/tests/report.md"
echo ""
echo -e "${YELLOW}记忆库:${NC}"
echo "  $MEMORY_DIR"
ls -la "$MEMORY_DIR/lessons/" 2>/dev/null || true
echo ""
echo -e "${YELLOW}提示: 下次运行会自动加载这些记忆${NC}"
