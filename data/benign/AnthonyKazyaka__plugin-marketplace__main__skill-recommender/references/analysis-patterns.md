# Analysis Patterns for Skill Recommendations

This reference maps common codebase patterns, frameworks, and characteristics to relevant skills. Use this to match detected patterns with existing skills.

## Table of Contents

- [Document Processing Patterns](#document-processing-patterns)
- [Web Development Patterns](#web-development-patterns)
- [Data Science & ML Patterns](#data-science--ml-patterns)
- [DevOps & Infrastructure Patterns](#devops--infrastructure-patterns)
- [Testing & Quality Patterns](#testing--quality-patterns)
- [Documentation Patterns](#documentation-patterns)
- [General Development Patterns](#general-development-patterns)

---

## Document Processing Patterns

### PDF Files (.pdf)
**Indicators:**
- Multiple `.pdf` files in directory
- PDF-related dependencies (pypdf, pdfplumber, PyPDF2)
- PDF manipulation scripts

**Recommended Skills:**
- `document-skills:pdf` - Comprehensive PDF manipulation toolkit

**Suggested Custom Skills:**
- Form processing automation for specific document types
- PDF report generation pipeline
- Invoice/receipt extraction system

### Word Documents (.docx)
**Indicators:**
- `.docx` files present
- python-docx or similar libraries
- Document templates

**Recommended Skills:**
- `document-skills:docx` - Document creation and editing with tracked changes

**Suggested Custom Skills:**
- Company document template system
- Report generation from data
- Contract/agreement automation

### Excel/Spreadsheets (.xlsx, .csv)
**Indicators:**
- `.xlsx` or `.csv` files
- openpyxl, pandas, xlsxwriter dependencies
- Data processing scripts

**Recommended Skills:**
- `document-skills:xlsx` - Spreadsheet creation, editing, and analysis

**Suggested Custom Skills:**
- Financial report generator
- Data import/export pipeline
- Automated spreadsheet analysis

### PowerPoint (.pptx)
**Indicators:**
- `.pptx` files present
- python-pptx library
- Presentation templates

**Recommended Skills:**
- `document-skills:pptx` - Presentation creation and editing

**Suggested Custom Skills:**
- Automated presentation generator from data
- Company slide deck templates
- Report presentation pipeline

---

## Web Development Patterns

### React Applications
**Indicators:**
- React in package.json
- `.jsx` or `.tsx` files
- React-related config files

**Recommended Skills:**
- `example-skills:artifacts-builder` - Complex React artifacts with shadcn/ui
- `example-skills:webapp-testing` - Frontend testing with Playwright

**Suggested Custom Skills:**
- Component library documentation generator
- React testing utilities
- API integration helpers

### Frontend Projects (General)
**Indicators:**
- HTML, CSS, JavaScript files
- package.json with frontend dependencies
- Build tools (webpack, vite, rollup)

**Recommended Skills:**
- `example-skills:webapp-testing` - Web application testing toolkit
- `example-skills:artifacts-builder` - Multi-component web artifacts

**Suggested Custom Skills:**
- UI component generator
- Design system integration
- Accessibility testing workflow

### Backend APIs
**Indicators:**
- Express, Flask, Django, FastAPI frameworks
- API route definitions
- Database connections

**Suggested Custom Skills:**
- API documentation generator
- Endpoint testing suite
- Authentication middleware helper
- Database migration manager

### Full-Stack Applications
**Indicators:**
- Both frontend and backend code
- Monorepo structure
- Shared types/schemas

**Suggested Custom Skills:**
- API contract validator
- End-to-end testing workflow
- Deployment automation
- Type generation from schema

---

## Data Science & ML Patterns

### Jupyter Notebooks
**Indicators:**
- `.ipynb` files
- Jupyter in dependencies
- Data analysis scripts

**Suggested Custom Skills:**
- Notebook standardization templates
- Data pipeline automation
- Reproducible analysis workflow
- Notebook testing framework

### Machine Learning Projects
**Indicators:**
- TensorFlow, PyTorch, scikit-learn
- Model files (.h5, .pkl, .pt)
- Training scripts

**Suggested Custom Skills:**
- Model training pipeline
- Experiment tracking system
- Model evaluation framework
- Data preprocessing utilities

### Data Processing
**Indicators:**
- pandas, numpy dependencies
- CSV/JSON data files
- ETL scripts

**Recommended Skills:**
- `document-skills:xlsx` - Spreadsheet data analysis

**Suggested Custom Skills:**
- Data validation framework
- ETL pipeline automation
- Data quality checks
- Schema migration tools

---

## DevOps & Infrastructure Patterns

### Docker/Containerization
**Indicators:**
- Dockerfile present
- docker-compose.yml
- Container registry config

**Suggested Custom Skills:**
- Container build automation
- Docker optimization helper
- Multi-stage build generator
- Container testing workflow

### Kubernetes
**Indicators:**
- K8s YAML manifests
- Helm charts
- k8s/ directory

**Suggested Custom Skills:**
- Manifest generator
- Deployment validator
- Resource quota calculator
- Rollout automation

### CI/CD
**Indicators:**
- .github/workflows/, .gitlab-ci.yml
- Jenkins files
- CI configuration

**Suggested Custom Skills:**
- Pipeline generator
- Test automation integration
- Deployment workflow
- Release management

### Infrastructure as Code
**Indicators:**
- Terraform files
- CloudFormation templates
- Ansible playbooks

**Suggested Custom Skills:**
- IaC template generator
- Resource provisioning automation
- Cost estimation helper
- Security compliance checker

---

## Testing & Quality Patterns

### Test Suites
**Indicators:**
- Jest, Pytest, Mocha frameworks
- test/ or tests/ directories
- Coverage configuration

**Recommended Skills:**
- `example-skills:webapp-testing` - Browser-based testing

**Suggested Custom Skills:**
- Test case generator
- Coverage improvement tool
- Test data factory
- Integration test framework

### Code Quality Tools
**Indicators:**
- ESLint, Prettier, Black, Flake8
- .pylintrc, .eslintrc files
- Pre-commit hooks

**Suggested Custom Skills:**
- Code review automation
- Style guide enforcer
- Refactoring helper
- Technical debt tracker

---

## Documentation Patterns

### Technical Documentation
**Indicators:**
- docs/ directory
- Sphinx, MkDocs, Docusaurus
- README files

**Recommended Skills:**
- `example-skills:internal-comms` - Internal communications templates

**Suggested Custom Skills:**
- API documentation generator
- Changelog automation
- README template system
- Code documentation helper

### Markdown Documentation
**Indicators:**
- Multiple `.md` files
- Documentation structure
- Markdown processors

**Suggested Custom Skills:**
- Documentation site generator
- Link checker
- Content organization helper
- Search index builder

---

## General Development Patterns

### Plugin Development
**Indicators:**
- `.claude-plugin/` directory
- Plugin manifest
- Skills, commands, or agents

**Recommended Skills:**
- `example-skills:plugin-creator` - Plugin development guide
- `example-skills:skill-creator` - Skill creation guide

### Python Projects
**Indicators:**
- Primarily `.py` files
- requirements.txt or pyproject.toml
- Python package structure

**Suggested Custom Skills:**
- Package management helper
- Virtual environment setup
- Dependency update checker
- Python testing framework

### Node.js Projects
**Indicators:**
- package.json
- node_modules/
- npm/yarn/pnpm usage

**Suggested Custom Skills:**
- Package.json manager
- Dependency audit helper
- Script runner automation
- Module bundling optimizer

### Git Repositories
**Indicators:**
- .git/ directory
- Git hooks
- Branch workflow

**Suggested Custom Skills:**
- Commit message helper
- PR template generator
- Branch management automation
- Git workflow guide

---

## Pattern Matching Strategy

When analyzing a codebase for skill recommendations:

1. **Run automated analysis** - Use `analyze_codebase.py` to detect files, frameworks, and patterns
2. **Match patterns** - Compare detected patterns with this reference
3. **Consider context** - Factor in conversation history and user goals
4. **Prioritize recommendations** - Rank skills by relevance and immediate usefulness
5. **Suggest custom skills** - Identify gaps where custom skills would add value

### Multi-Pattern Projects

Many projects match multiple patterns. Prioritize by:
- **User's stated goals** - What they're trying to accomplish
- **Recent conversation topics** - Skills relevant to current work
- **File frequency** - Patterns with most matching files
- **Framework complexity** - Areas where automation would save most time

### Emerging Patterns

If you detect patterns not listed here:
- Note the pattern characteristics
- Identify the workflow or task it supports
- Propose a custom skill that would streamline it
- Use similar patterns as templates for skill structure
