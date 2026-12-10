# Skills in Plugins

Skills are model-invoked capabilities that Claude Code uses automatically based on task context. When bundled in plugins, skills become available to all users who install the plugin.

## Skills vs Commands

**Skills** are autonomous - Claude decides when to use them:
- PDF processing skill activates when working with PDFs
- Data analysis skill activates when analyzing datasets
- Code review skill activates when reviewing code

**Commands** are explicit - users invoke them:
- `/deploy` to trigger deployment
- `/review-pr` to review a pull request
- `/generate-report` to create a report

Use skills for capabilities that should "just work" automatically. Use commands for explicit workflows.

## Adding Skills to Plugins

### Directory Structure

```
my-plugin/
├── .claude-plugin/
│   └── plugin.json
└── skills/
    ├── skill-one/
    │   ├── SKILL.md
    │   ├── scripts/
    │   ├── references/
    │   └── assets/
    └── skill-two/
        └── SKILL.md
```

### Creating a Skill

1. **Create skill directory** under `skills/`:
   ```bash
   mkdir -p my-plugin/skills/my-skill
   ```

2. **Create SKILL.md** with frontmatter:
   ```markdown
   ---
   name: my-skill
   description: What the skill does and when to use it
   ---

   # My Skill

   Instructions for Claude...
   ```

3. **Add supporting resources** (optional):
   - `scripts/` - Executable code
   - `references/` - Documentation to load into context
   - `assets/` - Files for output (templates, images, etc.)

For complete guidance on creating SKILL.md and organizing resources, use the skill-creator skill.

## Skill Development in Plugins

When developing skills for plugins, follow these guidelines:

### Use skill-creator

The skill-creator skill provides comprehensive guidance for:
- Planning skill structure
- Writing effective SKILL.md
- Organizing scripts, references, and assets
- Following best practices

Initialize new skills in the plugin:
```bash
python3 utils/init_skill.py my-skill --path my-plugin/skills
```

### Keep Skills Focused

Each skill should have a clear, focused purpose:
- ✓ "pdf-processor" - PDF manipulation and analysis
- ✓ "spreadsheet-analyzer" - Excel/CSV data analysis
- ✗ "office-tools" - Too broad, split into separate skills

### Write Clear Descriptions

The description field determines when Claude activates the skill:

**Good descriptions:**
```yaml
description: PDF processing tools for extracting text, merging documents, and filling forms. Use when working with PDF files.
```

**Poor descriptions:**
```yaml
description: Handles PDFs  # Too vague
```

Include:
- What the skill does
- When to use it
- Key capabilities or file types

### Validate Skills

Before adding to the plugin, validate each skill:

```bash
python3 utils/quick_validate.py my-plugin/skills/my-skill
```

## Multiple Skills in One Plugin

Plugins can bundle multiple related skills:

### Themed Collection
```
data-tools-plugin/
└── skills/
    ├── csv-processor/
    ├── json-analyzer/
    └── excel-handler/
```

### Domain-Specific Suite
```
web-dev-plugin/
└── skills/
    ├── react-helper/
    ├── api-tester/
    └── accessibility-checker/
```

### Skill Marketplace
```
useful-skills-plugin/
└── skills/
    ├── skill-creator/
    ├── plugin-creator/
    └── [more skills]/
```

## Skill Interaction with Other Components

### Skills + Commands

Skills can work alongside commands in the same plugin:

```
my-plugin/
├── commands/
│   └── analyze.md       # Explicit command to trigger analysis
└── skills/
    └── auto-analyzer/   # Automatic analysis when needed
        └── SKILL.md
```

Example: A data plugin might have:
- Skill: Auto-activates for CSV files
- Command: `/analyze-trends` for explicit trend analysis

### Skills + Scripts

Skills often reference scripts for deterministic operations:

```
skills/pdf-processor/
├── SKILL.md
└── scripts/
    ├── rotate_pdf.py
    ├── merge_pdfs.py
    └── extract_text.py
```

In SKILL.md:
```markdown
## Rotating PDFs

Use the `scripts/rotate_pdf.py` script for reliable PDF rotation:

```bash
python3 scripts/rotate_pdf.py input.pdf output.pdf --rotation 90
```
```

### Skills + References

Use references for detailed documentation that shouldn't bloat SKILL.md:

```
skills/api-helper/
├── SKILL.md
└── references/
    ├── endpoints.md
    ├── authentication.md
    └── examples.md
```

In SKILL.md:
```markdown
For complete API endpoint documentation, see [references/endpoints.md](references/endpoints.md).
```

## Testing Plugin Skills

After adding skills to a plugin, test them:

1. **Install plugin locally:**
   ```bash
   claude plugin install /path/to/my-plugin
   ```

2. **Trigger skill activation:**
   - Work with files/tasks that should activate the skill
   - Verify skill activates automatically
   - Test skill's guidance and outputs

3. **Check skill metadata:**
   - Run `/skills` to see installed skills
   - Verify description is clear and accurate

4. **Iterate:**
   - Update SKILL.md based on testing
   - Refine skill description for better activation
   - Add missing examples or edge cases

## Distribution Considerations

When distributing plugins with skills:

### Version Skills Independently

Consider tracking skill versions in SKILL.md comments:
```markdown
---
name: my-skill
description: Skill description
---
<!-- Skill version: 1.2.0 -->
```

### Document All Skills

In plugin README.md, list all included skills:
```markdown
## Included Skills

- **pdf-processor**: PDF manipulation and analysis
- **spreadsheet-analyzer**: Excel and CSV data analysis
- **data-visualizer**: Chart and graph generation
```

### Keep Skills Updated

When updating plugin versions:
- Update relevant skills
- Test all skills still work correctly
- Document changes in changelog

## Common Patterns

### Progressive Enhancement

Start with basic skill, add advanced features to references:

```
skills/my-skill/
├── SKILL.md              # Basic workflow
└── references/
    ├── advanced.md       # Advanced features
    └── troubleshooting.md
```

### Modular Organization

Split complex domains into focused skills:

```
skills/
├── pdf-reader/          # Reading and extracting
├── pdf-editor/          # Modifying PDFs
└── pdf-forms/           # Form handling
```

### Shared Resources

Multiple skills can share common assets:

```
my-plugin/
├── shared/              # Shared resources
│   └── templates/
└── skills/
    ├── skill-a/
    └── skill-b/
```

Reference shared resources: `../../shared/templates/`
