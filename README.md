# AI Mobile Starter

A minimal Android project with GitHub Actions workflows.

## Workflows
- **Build Android APK** runs on pushes to `main` or manually via Actions and uploads a debug APK artifact (14-day retention).
- **Gemini PR Review** reviews same-repository pull requests. Fork PRs are skipped. Add a repository secret named `GEMINI_API_KEY` to enable it.

## APK
Open GitHub Actions → Build Android APK → latest successful run → Artifacts → `app-debug-apk`.
