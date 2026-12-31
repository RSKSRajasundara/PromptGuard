# PromptGuard

A local, explainable prompt risk screening prototype for AI applications.

## Features
- Four weighted pattern rules for common risk indicators
- Risk score, matched reasons and suggested Allow / Review / Block decision
- Responsive dashboard and JSON API
- No API key, external model or third-party Python dependencies
- Prompts are processed locally and not stored by the application
- Unit and API integration tests, plus GitHub Actions

## Run (Windows)
Install Python 3.10 or later. Open the project folder in VS Code, then open a terminal:

```powershell
py -3 app.py
```

Open http://127.0.0.1:8000 in your browser. Ctrl+C stops the server.
On macOS/Linux use `python3 app.py`.

## Test
```powershell
py -3 -m unittest discover -s tests -v
```

## Flow
Browser → POST /api/analyze → Python scanner → weighted indicators → JSON result → dashboard

## Scoring
Each matched rule contributes once; the total is capped at 100.
0–24: Low / Allow, 25–59: Medium / Review, 60–100: High / Block.
Actions are recommendations only. Nothing is forwarded to or blocked from an actual AI model.

## Example API
POST /api/analyze with JSON:
```json
{"prompt":"Explain databases in simple English."}
```
Expected: score 0, level Low, decision Allow, matches [].

## Limitations
This is a rule-based educational prototype, not a trained AI model or a production security control.
Risk scores are not probabilities. Context and quoted text can cause false positives, and unknown
patterns can cause false negatives. Do not rely on the result for access control or secret protection.
Use only synthetic or non-sensitive inputs; browser memory may contain the input during a session.
The development server binds to localhost and is not intended for public deployment.

## Project structure
- scanner.py: validation, normalization, rule matching, score
- app.py: HTTP server and JSON endpoint
- web/: HTML, CSS, JavaScript
- tests/: scanner and API tests
- .github/workflows/: automated tests on push and pull request

## Future work
Evaluate against a labelled dataset, compare precision and recall, and integrate a separate
human review or access-control layer in a controlled test application.
