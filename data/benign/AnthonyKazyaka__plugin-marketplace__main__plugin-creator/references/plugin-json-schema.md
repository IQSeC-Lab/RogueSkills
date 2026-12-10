# plugin.json Schema Reference

The `plugin.json` file is the required manifest for all Claude Code plugins, located in `.claude-plugin/plugin.json`.

## Required Fields

### name
- **Type**: string
- **Format**: kebab-case (lowercase letters, numbers, and hyphens only)
- **Required**: Yes
- **Description**: Unique identifier for the plugin

**Examples:**
```json
"name": "my-plugin"
"name": "data-processor"
"name": "pdf-tools-2024"
```

**Invalid:**
```json
"name": "My Plugin"        // No spaces
"name": "my_plugin"        // No underscores
"name": "MyPlugin"         // No capital letters
```

### description
- **Type**: string
- **Required**: Yes
- **Description**: Clear, concise explanation of what the plugin does
- **Best practice**: Include both what the plugin does and when to use it

**Examples:**
```json
"description": "PDF processing tools for extracting, merging, and manipulating PDF documents"
"description": "Data analysis utilities for CSV, Excel, and JSON processing"
```

### version
- **Type**: string
- **Format**: Semantic versioning (MAJOR.MINOR.PATCH)
- **Required**: Yes
- **Description**: Plugin version number

**Examples:**
```json
"version": "1.0.0"
"version": "2.3.1"
"version": "0.1.0-beta"
```

### author
- **Type**: string
- **Required**: Yes
- **Description**: Author name or organization

**Examples:**
```json
"author": "Jane Doe"
"author": "Acme Corporation"
"author": "github.com/username"
```

## Optional Fields

### repository
- **Type**: string (URL)
- **Required**: No
- **Description**: URL to the plugin's source code repository

**Example:**
```json
"repository": "https://github.com/username/my-plugin"
```

### homepage
- **Type**: string (URL)
- **Required**: No
- **Description**: URL to plugin documentation or homepage

**Example:**
```json
"homepage": "https://my-plugin.dev"
```

## Complete Example

```json
{
  "name": "useful-skills",
  "description": "A curated marketplace of skills for enhancing Claude Code's capabilities across skill creation, development workflows, and specialized tasks",
  "version": "1.0.0",
  "author": "Your Name",
  "repository": "https://github.com/username/useful-skills",
  "homepage": "https://useful-skills.dev"
}
```

## Minimal Example

```json
{
  "name": "my-plugin",
  "description": "My plugin description",
  "version": "1.0.0",
  "author": "Author Name"
}
```

## Validation Rules

1. **JSON format**: Must be valid JSON
2. **All required fields**: name, description, version, author must be present
3. **Name format**: Must use kebab-case only
4. **Version format**: Should follow semantic versioning
5. **URLs**: If provided, should be valid URLs
