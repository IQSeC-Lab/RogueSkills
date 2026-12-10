# Skill Suggestion Templates and Examples

This reference provides templates and examples for suggesting new custom skills based on detected codebase patterns.

## Table of Contents

- [Suggestion Format](#suggestion-format)
- [Template by Skill Type](#template-by-skill-type)
- [Example Suggestions](#example-suggestions)
- [Suggestion Guidelines](#suggestion-guidelines)

---

## Suggestion Format

When suggesting a new custom skill, provide:

1. **Skill Name** - Descriptive, kebab-case identifier
2. **Purpose** - Clear 1-2 sentence explanation
3. **Key Features** - 3-5 capabilities the skill would provide
4. **Triggers** - When/how the skill would be used
5. **Resources Needed** - Scripts, references, or assets to bundle
6. **Example Use Cases** - 2-3 realistic scenarios

---

## Template by Skill Type

### Workflow Automation Skills

```markdown
**Suggested Skill: `[skill-name]`**

**Purpose:** [What workflow this automates and why it's valuable]

**Key Features:**
- [Feature 1: Specific capability]
- [Feature 2: Specific capability]
- [Feature 3: Specific capability]
- [Feature 4: Specific capability]

**When to Use:**
- [Trigger scenario 1]
- [Trigger scenario 2]
- [Trigger scenario 3]

**Bundled Resources:**
- `scripts/` - [What scripts would be included]
- `references/` - [What documentation would be included]
- `assets/` - [What templates/files would be included]

**Example Use Cases:**
1. "[User request example 1]"
2. "[User request example 2]"
3. "[User request example 3]"
```

### Document/Template Skills

```markdown
**Suggested Skill: `[skill-name]`**

**Purpose:** [What documents/templates this manages]

**Key Features:**
- Generate [document type] from [data source]
- Apply [company/team] standards and branding
- Validate [document requirements]
- Export to [formats]

**When to Use:**
- When creating [document type]
- When standardizing [output format]
- When automating [report/document workflow]

**Bundled Resources:**
- `assets/templates/` - [Template files]
- `references/guidelines.md` - [Style/content guidelines]
- `scripts/generator.py` - [Generation automation]

**Example Use Cases:**
1. "Generate [document type] for [purpose]"
2. "Create [output] from [data]"
```

### Integration/API Skills

```markdown
**Suggested Skill: `[skill-name]`**

**Purpose:** [What system/API this integrates with]

**Key Features:**
- Connect to [external system]
- Query [data sources]
- Transform [data format]
- Handle [authentication/errors]

**When to Use:**
- When working with [system/API name]
- When [specific integration task]
- When automating [workflow involving system]

**Bundled Resources:**
- `references/api-docs.md` - [API documentation]
- `references/schemas.md` - [Data schemas]
- `scripts/client.py` - [API client helper]

**Example Use Cases:**
1. "[Integration scenario 1]"
2. "[Integration scenario 2]"
```

### Testing/Quality Skills

```markdown
**Suggested Skill: `[skill-name]`**

**Purpose:** [What testing/quality aspect this addresses]

**Key Features:**
- Generate [test type] for [code/component]
- Validate [quality criteria]
- Report [metrics/issues]
- Automate [testing workflow]

**When to Use:**
- When writing tests for [component type]
- When validating [quality aspect]
- When analyzing [code/test coverage]

**Bundled Resources:**
- `scripts/test-generator.py` - [Test generation]
- `references/patterns.md` - [Testing patterns]
- `assets/fixtures/` - [Test data]

**Example Use Cases:**
1. "Generate tests for [component]"
2. "Validate [quality criteria]"
```

---

## Example Suggestions

### Example 1: API Documentation Generator

```markdown
**Suggested Skill: `api-doc-generator`**

**Purpose:** Automatically generate comprehensive API documentation from code annotations and OpenAPI/Swagger specifications.

**Key Features:**
- Parse OpenAPI/Swagger specs to extract endpoints
- Generate markdown documentation with examples
- Create interactive API reference pages
- Validate documentation completeness against code

**When to Use:**
- When creating or updating API documentation
- When onboarding new developers to the API
- When publishing API documentation to docs site
- After adding or modifying API endpoints

**Bundled Resources:**
- `scripts/parse_openapi.py` - OpenAPI spec parser
- `scripts/generate_docs.py` - Documentation generator
- `references/doc-template.md` - Documentation format guidelines
- `assets/templates/api-page.md` - Page template

**Example Use Cases:**
1. "Generate API docs from my OpenAPI spec"
2. "Update the API documentation for the new endpoints"
3. "Create a markdown reference for all REST endpoints"
```

### Example 2: Financial Report Generator

```markdown
**Suggested Skill: `financial-report-generator`**

**Purpose:** Generate standardized financial reports from transaction data, applying company-specific formatting and compliance requirements.

**Key Features:**
- Import transaction data from CSV/Excel/database
- Calculate financial metrics (revenue, expenses, margins)
- Apply company formatting and branding
- Generate reports in PDF and Excel formats
- Validate data completeness and accuracy

**When to Use:**
- When creating monthly/quarterly financial reports
- When analyzing transaction data for insights
- When preparing reports for stakeholders
- When standardizing financial output formats

**Bundled Resources:**
- `scripts/process_transactions.py` - Data processing
- `scripts/calculate_metrics.py` - Financial calculations
- `references/company-standards.md` - Report formatting rules
- `assets/report-template.xlsx` - Excel template
- `assets/report-template.pptx` - Presentation template

**Example Use Cases:**
1. "Generate Q3 financial report from transactions.csv"
2. "Create monthly revenue report with visualizations"
3. "Analyze expenses and generate summary report"
```

### Example 3: Container Deployment Automator

```markdown
**Suggested Skill: `container-deploy-automation`**

**Purpose:** Streamline Docker container builds, testing, and deployment to various environments with proper configuration management.

**Key Features:**
- Generate optimized Dockerfiles for different languages
- Create docker-compose configurations for local development
- Build multi-stage containers for production
- Validate container security and best practices
- Automate deployment to staging/production

**When to Use:**
- When containerizing new applications
- When optimizing existing Docker builds
- When deploying to container orchestration platforms
- When setting up local development environments

**Bundled Resources:**
- `scripts/optimize_dockerfile.py` - Dockerfile optimizer
- `scripts/validate_security.py` - Security scanner
- `references/best-practices.md` - Container best practices
- `assets/dockerfiles/` - Template Dockerfiles by language
- `assets/docker-compose/` - Common docker-compose patterns

**Example Use Cases:**
1. "Create a Dockerfile for my Python FastAPI app"
2. "Optimize my Node.js container for production"
3. "Generate docker-compose.yml for local development"
```

### Example 4: Database Migration Manager

```markdown
**Suggested Skill: `db-migration-manager`**

**Purpose:** Manage database schema migrations, version control, and deployment across development, staging, and production environments.

**Key Features:**
- Generate migration files from schema changes
- Validate migration safety (breaking changes, data loss)
- Track migration history and versioning
- Rollback capabilities with data preservation
- Support multiple databases (PostgreSQL, MySQL, SQLite)

**When to Use:**
- When modifying database schema
- When deploying database changes to production
- When creating new tables or columns
- When rolling back problematic migrations

**Bundled Resources:**
- `scripts/generate_migration.py` - Migration generator
- `scripts/validate_migration.py` - Safety validator
- `references/migration-patterns.md` - Common patterns
- `references/databases/` - DB-specific guides

**Example Use Cases:**
1. "Generate migration to add user_email column"
2. "Validate this migration before deploying to production"
3. "Create rollback script for last migration"
```

### Example 5: Component Library Builder

```markdown
**Suggested Skill: `react-component-library`**

**Purpose:** Generate, document, and maintain reusable React components following company design system and coding standards.

**Key Features:**
- Generate component boilerplate with TypeScript
- Create Storybook stories for component documentation
- Generate unit tests with React Testing Library
- Validate accessibility (a11y) compliance
- Apply company design tokens and styling

**When to Use:**
- When creating new React components
- When documenting component library
- When standardizing component patterns
- When testing component variations

**Bundled Resources:**
- `scripts/generate_component.py` - Component scaffolding
- `assets/component-templates/` - Boilerplate templates
- `references/design-system.md` - Design standards
- `references/component-api.md` - API guidelines

**Example Use Cases:**
1. "Create a new Button component with variants"
2. "Generate Storybook story for the Card component"
3. "Add unit tests for all form components"
```

---

## Suggestion Guidelines

### When to Suggest a Custom Skill

Suggest a custom skill when:

1. **Repetitive Workflow Detected** - Pattern of similar tasks that could be automated
2. **Domain-Specific Needs** - Company/team-specific processes not covered by general skills
3. **Complex Multi-Step Process** - Workflow requiring consistent execution of multiple steps
4. **Template/Boilerplate Needs** - Frequently created files that follow standard patterns
5. **Integration Requirements** - Connection to specific tools/APIs used by the project

### When NOT to Suggest a Skill

Avoid suggesting skills for:

1. **One-Time Tasks** - Unlikely to be repeated often enough to justify skill creation
2. **Overly General** - Too broad or vague to provide specific value
3. **Existing Coverage** - Already well-handled by available skills
4. **Too Simple** - Task simple enough that a skill adds minimal value
5. **Unclear Requirements** - Not enough information to define useful skill behavior

### Quality Criteria for Suggestions

Good skill suggestions should be:

- **Specific** - Clear, well-defined purpose and scope
- **Actionable** - User can immediately see how they'd use it
- **Valuable** - Saves significant time or ensures consistency
- **Feasible** - Resources needed are available or easily created
- **Focused** - Addresses one coherent set of related tasks

### Prioritizing Suggestions

When suggesting multiple skills, prioritize by:

1. **Immediate applicability** - Relevant to current user goals
2. **Frequency of use** - How often the skill would be invoked
3. **Time savings** - Impact on productivity
4. **Error reduction** - Value of consistency and automation
5. **Complexity** - Skills that simplify complex workflows rank higher

---

## Customizing Suggestions

Adapt suggestion templates based on:

- **User expertise level** - Adjust technical detail
- **Project maturity** - Early-stage vs. established projects have different needs
- **Team size** - Solo developer vs. team collaboration needs
- **Domain specifics** - Industry-specific requirements and terminology

Remember: The goal is to provide actionable, valuable suggestions that genuinely improve the user's workflow.
