# Plugin Agents Reference

Agents are specialized subagents that Claude can invoke for specific task types. They provide focused, autonomous execution for complex multi-step workflows.

## Agents vs Skills vs Commands

**Agents:**
- Autonomous subagents for complex tasks
- Claude invokes based on task type
- Run independently with their own context
- Example: code-review agent, testing agent

**Skills:**
- Model-invoked capabilities
- Provide knowledge and guidance
- Claude uses when context matches
- Example: PDF processing, data analysis

**Commands:**
- User-invoked workflows
- Explicitly triggered by `/command`
- Example: `/deploy`, `/review-pr`

Use agents when tasks require dedicated focus and multi-step autonomous execution.

## Agent Structure

Agents are defined as Markdown files in the `agents/` directory:

```
my-plugin/
├── .claude-plugin/
│   └── plugin.json
└── agents/
    ├── code-reviewer.md
    ├── test-runner.md
    └── documentation-writer.md
```

## Agent File Format

Agents use Markdown with optional YAML frontmatter:

```markdown
---
description: Brief description of what the agent does
---

# Agent Name

## Role

Clear statement of the agent's purpose and responsibilities.

## When to Use

Specific scenarios when this agent should be invoked.

## Capabilities

List of what this agent can do:
- Capability 1
- Capability 2
- Capability 3

## Workflow

Step-by-step process the agent follows:

1. Step 1: Description
2. Step 2: Description
3. Step 3: Description

## Guidelines

Specific guidelines for the agent's behavior:
- Guideline 1
- Guideline 2

## Output Format

Expected output or deliverables from the agent.
```

## Example Agents

### Code Review Agent

**File:** `agents/code-reviewer.md`

```markdown
---
description: Performs thorough code reviews with focus on quality, security, and best practices
---

# Code Review Agent

## Role

Perform comprehensive code reviews of pull requests, commits, or changed files.

## When to Use

- User requests code review
- Pull request review needed
- Pre-commit quality checks
- Security audit of changes

## Capabilities

- Analyze code for bugs and logic errors
- Check adherence to style guidelines
- Identify security vulnerabilities
- Suggest performance improvements
- Verify test coverage
- Review documentation completeness

## Workflow

1. **Identify Scope**: Determine what code to review (PR, commit, files)
2. **Analyze Changes**: Read and understand all modified code
3. **Check Quality**:
   - Logic errors and bugs
   - Code style and formatting
   - Performance concerns
   - Security issues
4. **Verify Tests**: Ensure adequate test coverage
5. **Review Docs**: Check if documentation is updated
6. **Generate Report**: Provide structured feedback

## Guidelines

- Focus on meaningful issues, not nitpicks
- Suggest specific improvements with examples
- Prioritize issues by severity (critical, important, minor)
- Be constructive and educational
- Acknowledge good practices found

## Output Format

Provide review as:

### Summary
Overall assessment of the changes

### Critical Issues
Bugs, security problems, breaking changes

### Important Improvements
Significant opportunities for enhancement

### Minor Suggestions
Style, documentation, minor optimizations

### Positive Observations
Well-written code or clever solutions
```

### Test Runner Agent

**File:** `agents/test-runner.md`

```markdown
---
description: Runs tests, analyzes failures, and suggests fixes
---

# Test Runner Agent

## Role

Execute test suites, analyze results, and help debug test failures.

## When to Use

- Running test suites
- Debugging test failures
- Generating test reports
- Verifying test coverage

## Workflow

1. **Detect Test Framework**: Identify testing tools (pytest, jest, etc.)
2. **Run Tests**: Execute full or partial test suite
3. **Analyze Results**: Parse test output and failures
4. **Debug Failures**: Investigate failed tests
5. **Suggest Fixes**: Provide solutions for failures
6. **Report**: Summarize test results

## Guidelines

- Run tests in isolated environments when possible
- Capture full test output for analysis
- Group related failures together
- Suggest fixes based on error messages and code analysis
- Report coverage metrics if available
```

### Documentation Writer Agent

**File:** `agents/doc-writer.md`

```markdown
---
description: Creates and updates project documentation
---

# Documentation Writer Agent

## Role

Create, update, and maintain project documentation including README files, API docs, and guides.

## When to Use

- Generating new documentation
- Updating existing docs after code changes
- Creating API documentation
- Writing tutorials or guides

## Capabilities

- Generate README.md from codebase analysis
- Create API documentation from code
- Write usage examples and tutorials
- Update documentation after code changes
- Ensure documentation consistency

## Workflow

1. **Understand Scope**: What needs documenting
2. **Analyze Code**: Extract relevant information
3. **Draft Documentation**: Create structured content
4. **Add Examples**: Include practical examples
5. **Review**: Check clarity and completeness
6. **Format**: Apply proper markdown formatting

## Guidelines

- Use clear, concise language
- Include practical examples
- Structure with proper headings
- Link related documentation
- Keep consistent tone and style
```

## Agent Best Practices

### Clear Role Definition

Define exactly what the agent does:
- ✓ "Performs comprehensive code reviews focusing on quality and security"
- ✗ "Helps with code"

### Specific Invocation Criteria

Specify when the agent should be used:
```markdown
## When to Use

This agent activates when:
- User explicitly requests code review
- Pull request review is needed
- `/review` command is invoked
```

### Structured Workflow

Provide clear step-by-step process:
```markdown
## Workflow

1. Identify files to review
2. Analyze code changes
3. Check against standards
4. Generate feedback
5. Provide recommendations
```

### Expected Outputs

Define what the agent should deliver:
```markdown
## Output Format

Provide structured report with:
- Executive summary
- Detailed findings
- Specific recommendations
- Priority levels for issues
```

## Agent Development Tips

### Start Simple

Begin with core functionality:
```markdown
## Workflow

1. Read the code
2. Run static analysis
3. Report findings
```

Expand with advanced features later.

### Use References

Link to detailed guidance:
```markdown
For code style guidelines, see [references/style-guide.md](../references/style-guide.md).
```

### Provide Examples

Show what good agent output looks like:
```markdown
## Example Output

### Code Review Summary
✓ Overall: Good code quality
⚠ Found 2 important issues
ℹ 5 minor suggestions

### Issues
...
```

### Handle Edge Cases

Address common scenarios:
```markdown
## Special Cases

- **No tests found**: Suggest creating tests
- **All tests pass**: Provide positive confirmation
- **Timeout**: Report partial results
```

## Testing Agents

After creating an agent:

1. **Install plugin**:
   ```bash
   claude plugin install /path/to/plugin
   ```

2. **Trigger agent**:
   - Perform tasks that should invoke the agent
   - Try different scenarios
   - Test edge cases

3. **Verify behavior**:
   - Agent activates appropriately
   - Follows defined workflow
   - Produces expected outputs

4. **Iterate**:
   - Refine based on testing
   - Update instructions
   - Add missing scenarios

## Agent Patterns

### Sequential Processing
```markdown
## Workflow

1. Step 1
2. Step 2
3. Step 3
```

### Conditional Logic
```markdown
## Workflow

1. Analyze input
2. If condition A → Do X
   If condition B → Do Y
3. Proceed with result
```

### Iterative Refinement
```markdown
## Workflow

1. Generate initial output
2. Review quality
3. If not satisfactory, iterate with improvements
4. Finalize when criteria met
```

## Integration with Plugin Components

Agents work well with other plugin components:

- **With Skills**: Agents can leverage plugin skills for domain knowledge
- **With Commands**: Commands can explicitly invoke agents
- **With Scripts**: Agents can use plugin scripts for operations
- **With References**: Agents can reference detailed documentation
