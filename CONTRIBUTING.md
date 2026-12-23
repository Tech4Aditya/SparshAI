# Contributing to SparshAI

Thank you for your interest in contributing to SparshAI.

SparshAI is an assistive-learning prototype focused on making a benzene
chemistry demonstration more accessible through image recognition, audio
explanations and a six-dot tactile Braille board.

## Current project scope

The current prototype is intentionally limited to benzene. Please do not
broaden molecule support, change the ESP32 communication protocol, or
present the demo Braille mapping as a production Braille standard
without discussing the change first.

## Before you start

1.  Read the project README.
2.  Check existing issues and pull requests to avoid duplicate work.
3.  For substantial changes, open an issue first to discuss the proposed
    approach.
4.  Never commit API keys, credentials, personal data or local `.env`
    files.

## Development workflow

1.  Fork the repository.
2.  Create a focused branch, for example:
    -   `fix/image-validation`
    -   `docs/setup-guide`
    -   `ui/accessibility-improvements`
3.  Make a small, clearly scoped change.
4.  Add or update tests where relevant.
5.  Run the available backend tests and checks.
6.  Open a pull request describing the problem, the change and how you
    tested it.

## Pull request checklist

-   [ ] The change matches the current prototype scope.
-   [ ] Existing functionality and the ESP32 serial protocol are
    preserved.
-   [ ] Tests were added or updated where appropriate.
-   [ ] Documentation was updated where necessary.
-   [ ] No secrets, API keys or generated environment files are
    included.
-   [ ] Accessibility implications have been considered.

## Reporting bugs

When reporting a bug, include: - A clear description of the issue. -
Steps to reproduce it. - Expected and actual behaviour. - Relevant logs
with secrets and personal information removed. - Your operating system
and relevant software versions.

## Code quality

Prefer readable, maintainable code over unnecessary abstractions. Keep
pull requests focused. Do not claim hardware verification unless the
change has been tested on the physical board.

By participating, you agree to follow the project's Code of Conduct.
