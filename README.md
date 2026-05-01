# GitHub Inbox Notifier

A desktop notifier application for Linux that polls the GitHub API for notifications and displays them using desktop notifications. It runs in the background with a system tray icon.

## Features

- Application runs with a System tray icon.
- Periodically polls the GitHub API for new notifications.
- Respects GitHub's rate limits using the "X-Poll-Interval" header to adjust polling frequency.
- Creates desktop notifications for new GitHub inbox items.

## Prerequisites

- Python 3.12 with `pip`
- A GitHub Personal Access Token (PAT) with `notifications` scope.

## Installation

1. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install .
   ```

## Configuration

You can provide your GitHub Personal Access Token in two ways:

1. **Environment Variable**:

   ```bash
   export GITHUB_TOKEN=your_token_here
   ```

1. **Configuration File**:
   Create a file at `~/.github_notifier/config.yml` with the following content:

   ```yaml
   token: "your_token_here"
   ```

## Usage

Run the application:

```bash
source venv/bin/activate
github-notifier
```

The application will start, place an icon in your system tray, and begin polling for notifications.

## Development

This project uses `pre-commit` hooks. To set up the development environment:

1. Install development dependencies:

   ```bash
   pip install -e ".[dev]"
   ```

1. Install the pre-commit hook:

   ```bash
   pre-commit install
   ```

The pre-commit hooks will automatically run:

- `ruff` for linting and formating Python code
- `mdformat` to format Markdown files
- `pytest` to run unit tests

### Running Tests

You can run the unit tests manually using `pytest`:

```bash
PYTHONPATH=src pytest
```

### Manual Linting and Formatting

```bash
ruff check .      # Lint
ruff check --fix . # Lint and fix
ruff format .     # Format
mdformat .        # Format Markdown
```
