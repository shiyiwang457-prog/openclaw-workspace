#!/bin/bash
# Self-Improvement Skill Extractor
# Extracts a learning into a reusable skill

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="$1"
DRY_RUN="${2:-}"

if [ -z "$SKILL_NAME" ]; then
    echo "Usage: $0 <skill-name> [--dry-run]"
    echo ""
    echo "Extracts a learning into a reusable skill package."
    exit 1
fi

# Validate skill name (lowercase, hyphens only)
if [[ ! "$SKILL_NAME" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
    echo "Error: Skill name must be lowercase with hyphens (e.g., 'my-new-skill')"
    exit 1
fi

SKILL_DIR="skills/$SKILL_NAME"

if [ -d "$SKILL_DIR" ]; then
    echo "Error: Skill '$SKILL_NAME' already exists at $SKILL_DIR"
    exit 1
fi

if [ "$DRY_RUN" = "--dry-run" ]; then
    echo "[DRY RUN] Would create skill at: $SKILL_DIR"
    echo "[DRY RUN] Would copy template from: $SCRIPT_DIR/../assets/SKILL-TEMPLATE.md"
    exit 0
fi

# Create skill directory
mkdir -p "$SKILL_DIR"

# Copy template
cp "$SCRIPT_DIR/../assets/SKILL-TEMPLATE.md" "$SKILL_DIR/SKILL.md"

# Replace placeholder in template
sed -i.bak "s/skill-name/$SKILL_NAME/g" "$SKILL_DIR/SKILL.md"
rm -f "$SKILL_DIR/SKILL.md.bak"

echo "✅ Created skill at: $SKILL_DIR"
echo ""
echo "Next steps:"
echo "1. Edit $SKILL_DIR/SKILL.md with your skill content"
echo "2. Add any supporting files to $SKILL_DIR/"
echo "3. Test the skill in a fresh session"
echo "4. Share with your team or publish"
