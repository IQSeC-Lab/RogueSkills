# Plugin Hooks Reference

Hooks are event handlers that execute in response to system events in Claude Code. They enable automation and custom workflows triggered by specific actions.

## Important Note

Hooks are primarily configured through Claude Code settings (`~/.claude/settings.json`) rather than being bundled with plugins. This reference documents how hooks work and how to configure them for use with your plugin.

## Available Hook Events

Claude Code supports nine hook events:

### PreToolUse
**Timing**: Before tool calls execute
**Capability**: Can block tool calls
**Use cases**:
- Validate tool parameters
- Add security checks
- Enforce policies
- Log tool usage

**Example:**
```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "echo 'About to run bash command'"
          }
        ]
      }
    ]
  }
}
```

### PostToolUse
**Timing**: After tool calls complete
**Use cases**:
- Run linters after file edits
- Format code after writing
- Log completed operations
- Trigger builds

**Example:**
```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "prettier --write ${file_path}"
          }
        ]
      }
    ]
  }
}
```

### UserPromptSubmit
**Timing**: When user submits a prompt, before processing
**Use cases**:
- Preprocess user input
- Add context automatically
- Validate requests

### Notification
**Timing**: When notifications are sent
**Use cases**:
- Log notifications
- Send to external systems
- Filter notifications

### Stop
**Timing**: When Claude Code finishes responding
**Use cases**:
- Run cleanup tasks
- Generate summaries
- Update status

### SubagentStop
**Timing**: When subagent tasks complete
**Use cases**:
- Process subagent results
- Log completion
- Trigger next steps

### PreCompact
**Timing**: Before compact operations
**Use cases**:
- Save state
- Log context about to be compacted

### SessionStart
**Timing**: When sessions start or resume
**Use cases**:
- Initialize environment
- Load project context
- Set up tools

### SessionEnd
**Timing**: When sessions end
**Use cases**:
- Cleanup operations
- Save session state
- Generate reports

## Hook Configuration Format

Hooks are configured in `~/.claude/settings.json`:

```json
{
  "hooks": {
    "EventName": [
      {
        "matcher": "ToolName or *",
        "hooks": [
          {
            "type": "command",
            "command": "shell command here"
          }
        ]
      }
    ]
  }
}
```

### Matchers

Matchers specify which tools trigger the hook:

**Specific tool:**
```json
"matcher": "Edit"
```

**Wildcard (all tools):**
```json
"matcher": "*"
```

**Multiple matchers:**
```json
[
  {
    "matcher": "Edit",
    "hooks": [...]
  },
  {
    "matcher": "Write",
    "hooks": [...]
  }
]
```

### Command Types

Hooks execute shell commands:

```json
{
  "type": "command",
  "command": "your-shell-command"
}
```

## Hook Examples

### Auto-format on File Write

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "prettier --write ${file_path}"
          }
        ]
      }
    ]
  }
}
```

### Lint After Edit

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit",
        "hooks": [
          {
            "type": "command",
            "command": "eslint --fix ${file_path}"
          }
        ]
      }
    ]
  }
}
```

### Log All Tool Usage

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "*",
        "hooks": [
          {
            "type": "command",
            "command": "echo '$(date): ${tool_name}' >> ~/.claude/tool_log.txt"
          }
        ]
      }
    ]
  }
}
```

### Security Check on Bash

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 ~/scripts/validate_bash.py '${command}'"
          }
        ]
      }
    ]
  }
}
```

### Run Tests After Code Changes

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit",
        "hooks": [
          {
            "type": "command",
            "command": "npm test"
          }
        ]
      }
    ]
  }
}
```

## Hook Variables

Hooks have access to context variables:

- `${file_path}` - Path to file (for file operations)
- `${tool_name}` - Name of the tool being used
- `${command}` - Command being executed (for Bash tool)

## Configuring Hooks

### Via Settings File

Edit `~/.claude/settings.json` directly:

```bash
code ~/.claude/settings.json
```

### Via /hooks Command

Use the `/hooks` command in Claude Code:

```
/hooks
```

This opens an interactive interface for configuring hooks.

## Plugin Hook Documentation

While hooks aren't bundled with plugins, you can document recommended hooks for your plugin:

**In plugin README.md:**

```markdown
## Recommended Hooks

For best experience with this plugin, configure these hooks:

### Auto-format Generated Code

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "prettier --write ${file_path}"
          }
        ]
      }
    ]
  }
}
```

Add this to your `~/.claude/settings.json` file.
```

## Best Practices

### Be Selective

Don't hook every event:
- ✓ Hook specific tools that need it
- ✗ Hook all tools with wildcard unless necessary

### Keep Commands Fast

Hooks run synchronously:
- ✓ Quick validation or formatting
- ✗ Long-running operations (use async where possible)

### Handle Failures Gracefully

Hooks can fail without breaking Claude:
```bash
prettier --write ${file_path} || true
```

### Test Thoroughly

Test hooks with various scenarios:
- Different file types
- Edge cases
- Error conditions

### Document for Users

Clearly explain:
- What the hook does
- Why it's useful
- How to configure it
- Potential side effects

## Hook Patterns

### Validation Pattern

```json
{
  "PreToolUse": [
    {
      "matcher": "ToolName",
      "hooks": [
        {
          "type": "command",
          "command": "validate_script.py && allow"
        }
      ]
    }
  ]
}
```

### Formatting Pattern

```json
{
  "PostToolUse": [
    {
      "matcher": "Write",
      "hooks": [
        {
          "type": "command",
          "command": "format_tool ${file_path}"
        }
      ]
    }
  ]
}
```

### Logging Pattern

```json
{
  "PostToolUse": [
    {
      "matcher": "*",
      "hooks": [
        {
          "type": "command",
          "command": "log_tool_usage.sh ${tool_name}"
        }
      ]
    }
  ]
}
```

## Troubleshooting Hooks

### Hook Not Firing

- Check matcher matches tool name exactly
- Verify event type is correct
- Check settings.json syntax

### Hook Failing

- Test command independently
- Check for proper quoting of variables
- Verify script permissions

### Performance Issues

- Profile hook execution time
- Consider async alternatives
- Reduce hook scope

## Advanced Hook Usage

### Conditional Execution

```bash
if [ "${file_path}" ends with ".py" ]; then
  pylint ${file_path}
fi
```

### Chaining Commands

```bash
prettier --write ${file_path} && eslint --fix ${file_path}
```

### Error Notification

```bash
linter ${file_path} || notify-send "Linting failed"
```
