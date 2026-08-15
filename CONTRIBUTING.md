# Contributing to SwasthyaSetu AI

Thank you for your interest in contributing! SwasthyaSetu AI is built for rural healthcare access in Gujarat — every improvement directly impacts real communities.

---

## Getting Started

1. **Fork** the repository and clone your fork locally.
2. Follow the [Quick Start](./README.md#quick-start-local-development) guide to get the backend and frontend running.
3. Create a feature branch from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

---

## Development Guidelines

### Backend (Python / FastAPI)

- Follow **PEP 8**. Run `flake8 app/` before committing.
- All new endpoints must have a Pydantic request and response schema.
- New agent logic goes in `app/agents/`. Agents must degrade gracefully — no unhandled exceptions that kill the pipeline.
- If you add a Granite prompt, add the corresponding mock path in `GraniteService` so `DEVELOPMENT_MODE=true` still works.
- **Safety-critical rule**: Never modify the deterministic red-flag list in `severity_agent.py` without explicit sign-off. Adding new red flags is always welcome; removing them is not.

### Frontend (React / TypeScript)

- Use functional components with hooks only. No class components.
- Follow the existing file structure: `pages/` for route-level components, `components/` for shared UI.
- All API calls go through the modules in `src/api/` — do not call `axios` directly from components.
- New string literals visible to users must be added to `src/i18n/` for both English and Gujarati.

### General

- Write clear, descriptive commit messages (`feat:`, `fix:`, `docs:`, `refactor:` prefixes).
- Keep pull requests focused on a single concern.
- Update `README.md` if your change affects setup, environment variables, or API endpoints.

---

## Medical Safety Obligations

Because this project is used in a healthcare context, contributors must observe the following non-negotiable rules:

1. **No prescriptions** — do not add any feature that recommends specific drug names, dosages, or treatment protocols to patients.
2. **No AI-only emergency detection** — all emergency classification must include deterministic rule-based logic. Do not replace or bypass `_check_red_flags()` in `severity_agent.py`.
3. **Always include the medical disclaimer** — any new AI-generated text shown to patients must end with the standard disclaimer: *"This is a preliminary assessment only and does not replace a qualified medical professional."*
4. **Conservative by default** — when uncertainty exists, escalate severity rather than downgrade it.

---

## Submitting a Pull Request

1. Ensure the backend starts cleanly: `python -m uvicorn app.main:app --reload`
2. Ensure the frontend builds: `npm run build`
3. Verify demo scenarios from the README still work end-to-end.
4. Open a PR against the `main` branch with:
   - A clear description of what was changed and why
   - Any new environment variables documented
   - Screenshots for UI changes

---

## Reporting Issues

Open a GitHub Issue with:
- A clear title and description
- Steps to reproduce (for bugs)
- Expected vs actual behaviour
- Any relevant logs from the backend console

For security vulnerabilities, please do **not** open a public issue. Contact the maintainers directly.

---

## Code of Conduct

Be respectful and constructive. This project serves vulnerable communities — please bring that same care to how you interact with other contributors.

---

*Built for Gujarat Hackathon 2026 | Challenge 19 | Powered by IBM Granite*
