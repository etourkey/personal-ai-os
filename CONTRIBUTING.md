# Contributing to Personal AI OS

Thank you for helping build a local-first, voice-first personal AI system. Contributions are welcome from developers, designers, testers and documentation writers, including first-time open-source contributors.

Before getting started, read the [Code of Conduct](CODE_OF_CONDUCT.md), [Security Policy](SECURITY.md), [project architecture](docs/architecture.md), and [roadmap](ROADMAP.md).

## Find something to work on

- Fix a reproducible bug or improve an existing test.
- Improve the documentation, onboarding, accessibility or UI.
- Look for issues labelled `good first issue` or `help wanted`.
- Propose larger changes (new integrations, storage migrations, model capabilities, or changes to the core privacy model) in an issue before writing substantial code. Describe the problem, intended user experience and trade-offs.
- For security vulnerabilities, use the private process in [SECURITY.md](SECURITY.md), not a public bug report.

## Development setup

Fork the [repository](https://github.com/kiranjoyalwaye-cpu/personal-ai-os) on GitHub, then clone **your fork**:

```bash
git clone https://github.com/YOUR_USERNAME/personal-ai-os.git
cd personal-ai-os
git remote add upstream https://github.com/kiranjoyalwaye-cpu/personal-ai-os.git
git fetch upstream
git switch -c fix/short-description upstream/main
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows: activate with `.\.venv\Scripts\Activate.ps1`. Python 3.10–3.13 are covered by CI.

Use an isolated, temporary state directory while developing. For example, on macOS/Linux:

```bash
export PAIOS_STORAGE="$(mktemp -d)"
python -m uvicorn gui.backend.server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/. No API key is necessary for the default offline mode. Never develop or test using your real personal state or API credentials. Use only synthetic data in tests and screenshots.

## Design and implementation principles

- **Local first:** persist personal state locally, avoid unnecessary network requests, and make outbound data transfers explicit.
- **Human review:** agents may propose changes but cannot approve or execute their own proposals; preserve the user's pause, override, rejection and consent controls.
- **Inspectable:** explain state transitions, keep audit provenance, and preserve compatibility with stored data. Do not claim access or capabilities the system lacks.
- **Voice first, not voice only:** keep an accessible text fallback, keyboard navigation, clear microphone state, and reduced-motion support. Keep the ambient surface calm and focus on one artifact at a time.
- **Minimal modules:** follow the existing Python/JavaScript architecture. Discuss new dependencies, databases or frameworks before adding them.
- **Secure by default:** keep the server loopback-only and single-user unless an explicitly reviewed authentication and security design is added. Render user/model text as text, and do not grant arbitrary tool or command execution.

## Run tests

```bash
python -m pytest -q
python -m compileall -q ai_os multi_agent gui
git diff --check
```

For frontend changes, also run the real browser smoke test:

```bash
python -m pip install playwright
python -m playwright install chromium
```

Start a **fresh** server with a temporary `PAIOS_STORAGE` on port 8765 in one terminal:

```bash
export PAIOS_STORAGE="$(mktemp -d)"
python -m uvicorn gui.backend.server:app --host 127.0.0.1 --port 8765
```

Then, from another terminal with the virtual environment activated:

```bash
python scripts/browser_smoke.py
```

Do not run the smoke test against real personal data. Browser microphone behavior in CI is simulated; if changing voice handling, test permissions and the text fallback in a supported browser as well. Model calls in automated tests must be mocked, not live paid API requests. Add a regression test when fixing a bug and document any setup needed to reproduce a change.

## Submit a pull request

1. Keep the change focused; avoid unrelated formatting changes.
2. Write clear commit messages. Include tests and update relevant documentation.
3. Commit and push your branch:

   ```bash
   git add <files>
   git commit -m "Describe the change"
   git push -u origin fix/short-description
   ```

4. Open a pull request against this repository's `main` branch. Fill out the template, link any relevant issue and explain what you tested.
5. For UI changes, attach before/after screenshots with synthetic data. For security-sensitive changes, follow the private reporting policy instead.
6. Respond to review comments. Maintainers may request changes, ask for additional tests, or close changes that do not align with the project. There is no guaranteed response or merge timeline.

Use Python type hints where useful, readable function names, and the conventions in the module you change. Prefer small, reviewable changes.

## Licensing contributions

The repository is licensed under the [MIT License](LICENSE). By submitting a contribution for inclusion, you are offering that contribution under the same license and confirming that you have permission to contribute it. Identify third-party material and its license; do not include secrets, private data, or code you cannot legally share. AI-assisted contributions are welcome when you have reviewed them, can explain them and have verified the result.
