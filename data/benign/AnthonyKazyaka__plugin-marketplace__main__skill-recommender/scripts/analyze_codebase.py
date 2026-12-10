#!/usr/bin/env python3
"""
Codebase Analysis Script for Skill Recommendations

Analyzes a codebase to detect:
- File types and extensions
- Programming languages
- Frameworks and libraries
- Project structure patterns
- Tech stack components

Usage:
    python3 analyze_codebase.py <directory> [--depth N] [--json]

Examples:
    python3 analyze_codebase.py /path/to/project
    python3 analyze_codebase.py . --depth 3
    python3 analyze_codebase.py /path/to/project --json
"""

import os
import sys
import json
from pathlib import Path
from collections import defaultdict, Counter
from typing import Dict, List, Set, Tuple


# Common directories to skip
SKIP_DIRS = {
    'node_modules', '.git', '__pycache__', '.venv', 'venv', 'env',
    'dist', 'build', '.next', '.cache', 'coverage', 'vendor',
    '.idea', '.vscode', '.pytest_cache', 'target', 'bin', 'obj'
}

# Framework/library detection patterns
FRAMEWORK_PATTERNS = {
    # Frontend frameworks
    'React': ['package.json:react', 'jsx', 'tsx', '.jsx', '.tsx'],
    'Vue': ['package.json:vue', '.vue'],
    'Angular': ['package.json:@angular', 'angular.json'],
    'Svelte': ['package.json:svelte', '.svelte'],
    'Next.js': ['next.config.js', 'next.config.mjs', 'next.config.ts'],

    # Backend frameworks
    'Django': ['manage.py', 'settings.py', 'urls.py', 'requirements.txt:django'],
    'Flask': ['app.py', 'requirements.txt:flask'],
    'FastAPI': ['requirements.txt:fastapi', 'pyproject.toml:fastapi'],
    'Express': ['package.json:express'],
    'Rails': ['Gemfile:rails', 'config/application.rb'],

    # Build tools
    'Webpack': ['webpack.config.js', 'webpack.config.ts'],
    'Vite': ['vite.config.js', 'vite.config.ts'],
    'Rollup': ['rollup.config.js'],

    # Testing frameworks
    'Jest': ['package.json:jest', 'jest.config.js'],
    'Pytest': ['pytest.ini', 'conftest.py', 'requirements.txt:pytest'],
    'Mocha': ['package.json:mocha'],

    # Containerization
    'Docker': ['Dockerfile', 'docker-compose.yml', '.dockerignore'],
    'Kubernetes': ['*.yaml:kind:', 'k8s/', 'kubernetes/'],

    # Cloud platforms
    'AWS': ['serverless.yml', 'template.yaml:AWS', '.aws/'],
    'GCP': ['app.yaml', 'cloudbuild.yaml'],
    'Azure': ['azure-pipelines.yml'],

    # Documentation
    'Sphinx': ['conf.py:sphinx', 'docs/conf.py'],
    'MkDocs': ['mkdocs.yml'],

    # Data/ML
    'Jupyter': ['.ipynb'],
    'TensorFlow': ['requirements.txt:tensorflow', 'pyproject.toml:tensorflow'],
    'PyTorch': ['requirements.txt:torch', 'pyproject.toml:torch'],
}

# File type categories
FILE_CATEGORIES = {
    'Code': ['.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.go', '.rs', '.c', '.cpp', '.cs', '.rb', '.php'],
    'Web': ['.html', '.css', '.scss', '.sass', '.less'],
    'Config': ['.json', '.yaml', '.yml', '.toml', '.ini', '.env', '.config'],
    'Documentation': ['.md', '.rst', '.txt', '.adoc'],
    'Data': ['.csv', '.json', '.xml', '.parquet', '.db', '.sqlite'],
    'Images': ['.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.webp'],
    'Documents': ['.pdf', '.docx', '.pptx', '.xlsx'],
    'Notebooks': ['.ipynb'],
}


def should_skip(path: Path) -> bool:
    """Check if a directory should be skipped."""
    return any(skip in path.parts for skip in SKIP_DIRS)


def analyze_file_types(root_path: Path, max_depth: int = None) -> Dict[str, int]:
    """Count files by extension."""
    file_counts = Counter()

    for root, dirs, files in os.walk(root_path):
        current_path = Path(root)

        # Calculate depth
        if max_depth is not None:
            depth = len(current_path.relative_to(root_path).parts)
            if depth >= max_depth:
                dirs[:] = []  # Don't recurse deeper
                continue

        # Skip unwanted directories
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]

        for file in files:
            ext = Path(file).suffix.lower()
            if ext:
                file_counts[ext] += 1

    return dict(file_counts)


def categorize_files(file_counts: Dict[str, int]) -> Dict[str, int]:
    """Categorize file extensions into broader categories."""
    categories = defaultdict(int)

    for ext, count in file_counts.items():
        categorized = False
        for category, extensions in FILE_CATEGORIES.items():
            if ext in extensions:
                categories[category] += count
                categorized = True
                break

        if not categorized:
            categories['Other'] += count

    return dict(categories)


def detect_frameworks(root_path: Path) -> Set[str]:
    """Detect frameworks and libraries used in the project."""
    detected = set()

    # Check for specific files
    for framework, patterns in FRAMEWORK_PATTERNS.items():
        for pattern in patterns:
            # File name pattern
            if ':' not in pattern:
                # Check if file exists
                if '*' in pattern:
                    # Glob pattern
                    if list(root_path.glob(f"**/{pattern}")):
                        detected.add(framework)
                        break
                else:
                    # Exact file name
                    if list(root_path.glob(f"**/{pattern}")):
                        detected.add(framework)
                        break
            else:
                # File content pattern (file:content)
                file_pattern, content = pattern.split(':', 1)
                matching_files = list(root_path.glob(f"**/{file_pattern}"))
                for file_path in matching_files:
                    try:
                        if file_path.is_file():
                            content_str = file_path.read_text(encoding='utf-8', errors='ignore')
                            if content in content_str:
                                detected.add(framework)
                                break
                    except Exception:
                        continue

    return detected


def detect_project_type(root_path: Path, frameworks: Set[str], file_counts: Dict[str, int]) -> List[str]:
    """Determine the type of project based on files and frameworks."""
    project_types = []

    # Check for common project indicators
    if '.py' in file_counts or any('requirements' in str(f) for f in root_path.glob('requirements*.txt')):
        project_types.append('Python Project')

    if 'package.json' in [f.name for f in root_path.glob('*')]:
        project_types.append('Node.js Project')

    if any(fw in frameworks for fw in ['React', 'Vue', 'Angular', 'Svelte']):
        project_types.append('Frontend Web Application')

    if any(fw in frameworks for fw in ['Django', 'Flask', 'FastAPI', 'Express', 'Rails']):
        project_types.append('Backend Web Application')

    if 'Dockerfile' in [f.name for f in root_path.glob('*')]:
        project_types.append('Containerized Application')

    if '.ipynb' in file_counts:
        project_types.append('Data Science/ML Project')

    if any(fw in frameworks for fw in ['TensorFlow', 'PyTorch']):
        project_types.append('Machine Learning Project')

    if any((root_path / d).exists() for d in ['docs', 'documentation']):
        project_types.append('Documentation Project')

    return project_types if project_types else ['General Software Project']


def get_language_stats(file_counts: Dict[str, int]) -> Dict[str, int]:
    """Determine primary programming languages."""
    language_map = {
        '.py': 'Python',
        '.js': 'JavaScript',
        '.ts': 'TypeScript',
        '.jsx': 'JavaScript (React)',
        '.tsx': 'TypeScript (React)',
        '.java': 'Java',
        '.go': 'Go',
        '.rs': 'Rust',
        '.c': 'C',
        '.cpp': 'C++',
        '.cs': 'C#',
        '.rb': 'Ruby',
        '.php': 'PHP',
        '.swift': 'Swift',
        '.kt': 'Kotlin',
    }

    languages = Counter()
    for ext, count in file_counts.items():
        if ext in language_map:
            languages[language_map[ext]] += count

    return dict(languages)


def analyze_codebase(directory: str, max_depth: int = None) -> Dict:
    """
    Perform comprehensive codebase analysis.

    Returns a dictionary with analysis results.
    """
    root_path = Path(directory).resolve()

    if not root_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    # Gather analysis data
    file_counts = analyze_file_types(root_path, max_depth)
    file_categories = categorize_files(file_counts)
    frameworks = detect_frameworks(root_path)
    languages = get_language_stats(file_counts)
    project_types = detect_project_type(root_path, frameworks, file_counts)

    total_files = sum(file_counts.values())

    return {
        'directory': str(root_path),
        'total_files': total_files,
        'file_counts': dict(sorted(file_counts.items(), key=lambda x: x[1], reverse=True)[:20]),
        'file_categories': dict(sorted(file_categories.items(), key=lambda x: x[1], reverse=True)),
        'languages': dict(sorted(languages.items(), key=lambda x: x[1], reverse=True)),
        'frameworks': sorted(list(frameworks)),
        'project_types': project_types,
    }


def format_analysis(analysis: Dict) -> str:
    """Format analysis results as human-readable text."""
    lines = []
    lines.append(f"=" * 70)
    lines.append(f"CODEBASE ANALYSIS: {analysis['directory']}")
    lines.append(f"=" * 70)
    lines.append("")

    lines.append(f"Total Files: {analysis['total_files']}")
    lines.append("")

    if analysis['project_types']:
        lines.append("Project Type(s):")
        for pt in analysis['project_types']:
            lines.append(f"  • {pt}")
        lines.append("")

    if analysis['languages']:
        lines.append("Primary Languages:")
        for lang, count in analysis['languages'].items():
            lines.append(f"  • {lang}: {count} files")
        lines.append("")

    if analysis['frameworks']:
        lines.append("Detected Frameworks/Tools:")
        for fw in analysis['frameworks']:
            lines.append(f"  • {fw}")
        lines.append("")

    if analysis['file_categories']:
        lines.append("File Categories:")
        for cat, count in analysis['file_categories'].items():
            lines.append(f"  • {cat}: {count} files")
        lines.append("")

    lines.append("Top File Extensions:")
    for ext, count in list(analysis['file_counts'].items())[:10]:
        lines.append(f"  • {ext}: {count} files")

    lines.append("")
    lines.append("=" * 70)

    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: analyze_codebase.py <directory> [--depth N] [--json]")
        sys.exit(1)

    directory = sys.argv[1]
    max_depth = None
    output_json = False

    # Parse arguments
    for i, arg in enumerate(sys.argv[2:], start=2):
        if arg == '--depth' and i + 1 < len(sys.argv):
            max_depth = int(sys.argv[i + 1])
        elif arg == '--json':
            output_json = True

    try:
        analysis = analyze_codebase(directory, max_depth)

        if output_json:
            print(json.dumps(analysis, indent=2))
        else:
            print(format_analysis(analysis))

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
