#!/usr/bin/env python3
"""
Quick Directory Scanner for Skill Recommendations

Provides a fast overview of directory structure and key files.

Usage:
    python3 scan_directory.py <directory> [--max-files N]

Examples:
    python3 scan_directory.py /path/to/project
    python3 scan_directory.py . --max-files 50
"""

import os
import sys
from pathlib import Path
from typing import List, Tuple


# Common directories to skip
SKIP_DIRS = {
    'node_modules', '.git', '__pycache__', '.venv', 'venv', 'env',
    'dist', 'build', '.next', '.cache', 'coverage', 'vendor',
    '.idea', '.vscode', '.pytest_cache', 'target', 'bin', 'obj'
}

# Important files to highlight
IMPORTANT_FILES = {
    'package.json', 'requirements.txt', 'pyproject.toml', 'Cargo.toml',
    'Dockerfile', 'docker-compose.yml', 'Makefile', 'README.md',
    'setup.py', 'manage.py', 'Gemfile', 'go.mod', 'pom.xml',
    'tsconfig.json', 'webpack.config.js', 'vite.config.js',
    'next.config.js', 'angular.json', 'vue.config.js',
}


def get_directory_tree(root_path: Path, max_depth: int = 3, max_files: int = 100) -> Tuple[List[str], List[str]]:
    """
    Generate a simplified directory tree.

    Returns:
        Tuple of (tree_lines, important_files)
    """
    tree_lines = []
    important_files = []
    file_count = 0

    def add_tree_line(path: Path, prefix: str = "", is_last: bool = True):
        nonlocal file_count

        # Skip if we've hit max files
        if file_count >= max_files:
            return

        name = path.name
        connector = "└── " if is_last else "├── "

        if path.is_dir():
            tree_lines.append(f"{prefix}{connector}{name}/")

            # Check depth
            try:
                depth = len(path.relative_to(root_path).parts)
                if depth >= max_depth:
                    return
            except ValueError:
                return

            # Skip unwanted directories
            if name in SKIP_DIRS:
                return

            # List directory contents
            try:
                contents = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name))
                for i, child in enumerate(contents):
                    if file_count >= max_files:
                        break
                    is_last_child = i == len(contents) - 1
                    extension = "    " if is_last else "│   "
                    add_tree_line(child, prefix + extension, is_last_child)
            except PermissionError:
                pass
        else:
            tree_lines.append(f"{prefix}{connector}{name}")
            file_count += 1

            # Track important files
            if name in IMPORTANT_FILES:
                important_files.append(str(path.relative_to(root_path)))

    tree_lines.append(f"{root_path.name}/")
    try:
        contents = sorted(root_path.iterdir(), key=lambda p: (not p.is_dir(), p.name))
        for i, child in enumerate(contents):
            if file_count >= max_files:
                tree_lines.append("... (truncated)")
                break
            add_tree_line(child, "", i == len(contents) - 1)
    except PermissionError:
        tree_lines.append("... (permission denied)")

    return tree_lines, important_files


def scan_directory(directory: str, max_files: int = 100) -> dict:
    """
    Scan a directory and return structured information.
    """
    root_path = Path(directory).resolve()

    if not root_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    tree_lines, important_files = get_directory_tree(root_path, max_files=max_files)

    return {
        'directory': str(root_path),
        'tree': tree_lines,
        'important_files': important_files,
    }


def format_scan(scan_result: dict) -> str:
    """Format scan results as human-readable text."""
    lines = []
    lines.append(f"=" * 70)
    lines.append(f"DIRECTORY SCAN: {scan_result['directory']}")
    lines.append(f"=" * 70)
    lines.append("")

    if scan_result['important_files']:
        lines.append("Important Files Detected:")
        for file in scan_result['important_files']:
            lines.append(f"  • {file}")
        lines.append("")

    lines.append("Directory Structure:")
    lines.extend(scan_result['tree'])
    lines.append("")
    lines.append("=" * 70)

    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: scan_directory.py <directory> [--max-files N]")
        sys.exit(1)

    directory = sys.argv[1]
    max_files = 100

    # Parse arguments
    for i, arg in enumerate(sys.argv[2:], start=2):
        if arg == '--max-files' and i + 1 < len(sys.argv):
            max_files = int(sys.argv[i + 1])

    try:
        scan_result = scan_directory(directory, max_files)
        print(format_scan(scan_result))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
