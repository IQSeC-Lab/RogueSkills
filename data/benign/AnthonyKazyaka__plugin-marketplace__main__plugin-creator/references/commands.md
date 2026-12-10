# Plugin Commands Reference

Commands are custom slash commands that users explicitly invoke to trigger specific workflows.

## Command File Structure

Commands are Markdown files stored in the `commands/` directory with YAML frontmatter.

### Basic Structure

```markdown
---
description: Brief description of what the command does
---

# Command Name

Detailed instructions for Claude on how to execute this command.

Include:
- Step-by-step procedures
- Expected arguments
- Examples
- Any special considerations
```

## File Naming

Command files should use kebab-case and match the desired slash command name:

- `commands/deploy.md` → `/deploy`
- `commands/review-pr.md` → `/review-pr`
- `commands/generate-report.md` → `/generate-report`

## Subdirectories for Organization

Commands can be organized in subdirectories for namespacing:

```
commands/
├── deploy/
│   ├── production.md    → /deploy:production
│   └── staging.md       → /deploy:staging
└── git/
    ├── cleanup.md       → /git:cleanup
    └── squash.md        → /git:squash
```

## Command Arguments

Commands can accept arguments that are passed after the command name:

```bash
/deploy production
/review-pr 123
/generate-report monthly
```

Reference arguments in your command markdown:

```markdown
---
description: Deploy application to specified environment
---

# Deploy Command

Deploy the application to the environment specified in the first argument.

Steps:
1. Validate the environment name (production, staging, development)
2. Run pre-deployment checks for {environment}
3. Build and deploy to {environment}
4. Verify deployment success
```

## Advanced Frontmatter

Beyond `description`, commands support additional frontmatter fields:

### allowed-tools

Restrict which tools the command can use:

```markdown
---
description: Review code for style issues
allowed-tools:
  - Read
  - Grep
  - Bash
---
```

### model

Specify which model to use for this command:

```markdown
---
description: Quick syntax check
model: claude-3-haiku
---
```

### argument-hint

Provide hints about expected arguments:

```markdown
---
description: Deploy to environment
argument-hint: <environment> [options]
---
```

## Command Examples

### Simple Command

**File:** `commands/lint.md`

```markdown
---
description: Run linting checks on the codebase
---

# Lint Command

Run the project's linting tools and report any issues:

1. Detect the linting tools available (eslint, pylint, etc.)
2. Run the linter
3. Parse and summarize the results
4. Suggest fixes for common issues
```

### Command with Arguments

**File:** `commands/create-component.md`

```markdown
---
description: Create a new React component
argument-hint: <component-name> [--typescript]
---

# Create Component Command

Create a new React component with the specified name.

Arguments:
- component-name: Name of the component (PascalCase)
- --typescript: Optional flag to use TypeScript

Steps:
1. Validate component name format
2. Determine if TypeScript or JavaScript
3. Create component file with boilerplate
4. Create test file
5. Update index exports if needed
```

### Workflow Command

**File:** `commands/release.md`

```markdown
---
description: Prepare and create a new release
---

# Release Command

Complete release workflow:

1. **Version Bump**: Prompt user for version type (major/minor/patch)
2. **Changelog**: Update CHANGELOG.md with recent changes
3. **Tests**: Run full test suite
4. **Build**: Create production build
5. **Git**: Commit changes and create git tag
6. **Verify**: Show summary and ask for confirmation before pushing
```

## Best Practices

### Clear Descriptions
Make descriptions specific about what the command does:
- ✓ "Deploy application to production environment"
- ✗ "Deploy stuff"

### Detailed Instructions
Provide step-by-step instructions so Claude knows exactly what to do:
- List specific steps
- Include validation and error handling
- Mention expected outputs

### Handle Arguments
Document expected arguments and validate them:
```markdown
Arguments:
- environment: Must be one of [production, staging, development]

1. Validate environment argument is provided and valid
2. If invalid, show usage and exit
3. Proceed with deployment...
```

### User Interaction
Commands can prompt users for input when needed:
```markdown
1. Ask user to confirm deployment target
2. Show what will be deployed
3. Wait for explicit confirmation
4. Proceed with deployment
```

### Error Handling
Include instructions for handling common errors:
```markdown
If deployment fails:
1. Show error message
2. Suggest common fixes
3. Ask if user wants to retry
```

## Command Invocation

Users invoke commands with:
- `/command-name` - Direct invocation (if no conflicts)
- `/plugin-name:command-name` - Fully qualified name
- `/command-name arg1 arg2` - With arguments

Commands appear in `/help` output once the plugin is installed.
