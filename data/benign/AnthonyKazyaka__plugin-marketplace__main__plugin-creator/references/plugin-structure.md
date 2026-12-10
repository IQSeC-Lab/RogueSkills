# Plugin Structure Reference

This reference provides detailed information about plugin initialization, directory structure, and common plugin patterns.

## Basic Plugin Directory Structure

When creating a new plugin from scratch, establish this basic structure:

```bash
mkdir -p my-plugin/.claude-plugin
```

Create the required `plugin.json` manifest in `.claude-plugin/`:

```json
{
  "name": "my-plugin",
  "description": "Brief description of what the plugin does",
  "version": "1.0.0",
  "author": "Your Name"
}
```

### plugin.json Field Requirements

**Required fields:**
- `name`: Unique identifier in kebab-case (lowercase, hyphens only)
- `description`: Clear explanation of plugin purpose
- `version`: Semantic versioning (e.g., "1.0.0")
- `author`: Author name or organization

**Optional fields:**
- `repository`: URL to source repository
- `homepage`: URL to documentation or homepage

## Common Plugin Patterns

### Single-Skill Plugin

Simple plugins that bundle one skill with supporting resources:

```
my-plugin/
├── .claude-plugin/
│   └── plugin.json
└── skills/
    └── my-skill/
        ├── SKILL.md
        ├── scripts/
        └── references/
```

**When to use:** For focused, single-purpose capabilities that need bundled resources (scripts, references, assets).

**Example use cases:**
- PDF processing plugin with form-filling scripts
- Brand guidelines plugin with company assets
- Database query plugin with schema references

### Multi-Skill Marketplace

Curated collection of related skills:

```
skills-plugin/
├── .claude-plugin/
│   └── plugin.json
└── skills/
    ├── skill-one/
    ├── skill-two/
    └── skill-three/
```

**When to use:** For distributing multiple related skills as a cohesive package.

**Example use cases:**
- Document processing suite (PDF, DOCX, XLSX skills)
- Development workflow tools (testing, linting, deployment skills)
- Company-specific utilities (internal APIs, templates, guidelines)

### Command-Heavy Plugin

Workflow automation with multiple commands:

```
workflows-plugin/
├── .claude-plugin/
│   └── plugin.json
└── commands/
    ├── deploy.md
    ├── review.md
    └── generate-report.md
```

**When to use:** For explicit user-invoked workflows that follow consistent patterns.

**Example use cases:**
- Deployment workflows (/deploy staging, /deploy production)
- Code review automation (/review-pr, /review-security)
- Report generation (/generate-report sales, /generate-report metrics)

### Full-Featured Plugin

Comprehensive plugin with all component types:

```
complete-plugin/
├── .claude-plugin/
│   └── plugin.json
├── commands/
│   ├── command-one.md
│   └── command-two.md
├── agents/
│   ├── agent-one.md
│   └── agent-two.md
├── skills/
│   ├── skill-one/
│   └── skill-two/
├── hooks/
│   └── hooks.json
└── .mcp.json
```

**When to use:** For complex integrations that need both automatic (skills/agents) and explicit (commands) capabilities, plus event handling (hooks) and external tool integration (MCP).

**Example use cases:**
- Complete development environment setup
- End-to-end project management integration
- Comprehensive testing and CI/CD toolkit

## Plugin Component Integration

### Skills in Plugins

Skills are automatically discovered from the `skills/` directory. No manual registration needed.

**Structure:**
```
my-plugin/
└── skills/
    └── skill-name/
        └── SKILL.md (with frontmatter)
```

See [skills-in-plugins.md](skills-in-plugins.md) for complete details.

### Commands in Plugins

Commands must be in the `commands/` directory with `.md` extension.

**Structure:**
```
my-plugin/
└── commands/
    └── command-name.md (with description frontmatter)
```

See [commands.md](commands.md) for complete details.

### Agents in Plugins

Agents must be in the `agents/` directory with `.md` extension.

**Structure:**
```
my-plugin/
└── agents/
    └── agent-name.md
```

See [agents.md](agents.md) for complete details.

### Hooks in Plugins

Hooks are configured through `hooks/hooks.json`.

**Structure:**
```
my-plugin/
└── hooks/
    └── hooks.json
```

See [hooks.md](hooks.md) for complete details.

### MCP Servers in Plugins

MCP integration configured through `.mcp.json` at plugin root.

**Structure:**
```
my-plugin/
└── .mcp.json
```

See [mcp-integration.md](mcp-integration.md) for complete details.

## Best Practices

### Plugin Scope

- **Focus on coherence**: Keep plugins focused on a related set of capabilities
- **Consider splitting**: Unrelated features should be separate plugins
- **Bundle strategically**: Group commands, agents, and skills that work together

### Naming Conventions

- **Use kebab-case**: my-plugin-name (lowercase with hyphens)
- **Be descriptive**: Names should clearly indicate purpose
- **Avoid conflicts**: Don't use generic names that might clash

### Versioning

- **Use semantic versioning**: MAJOR.MINOR.PATCH format
- **Document changes**: Note breaking changes in version updates
- **Test thoroughly**: Validate updates before releasing new versions

### Documentation

- **Clear plugin.json descriptions**: Users see this first
- **Document commands**: Include usage examples and argument descriptions
- **Provide skill examples**: Show concrete use cases for skills
- **User-facing README**: Create README.md outside plugin structure for users
