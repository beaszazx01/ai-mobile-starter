# AI Mobile Starter

A small Android starter project for the workflow:

- **ChatGPT:** plan features, write/edit code, and coordinate changes (human copies changes into GitHub initially).
- **Gemini:** review pull request diffs for actionable issues.
- **GitHub:** source repository and version history.
- **GitHub Actions:** build a debug APK and attach it as an artifact.

## 1. Upload these files to your repository

Upload the contents of this ZIP (not the ZIP itself) to the root of your GitHub repository. Keep the `.github/workflows` folder.


## 2. Add Gemini key (optional, for PR reviews)

1. Create an API key in Google AI Studio.
2. In GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
3. Name it `GEMINI_API_KEY` and paste the key into the secret value. Never commit the key or share it in chat.
4. Create a pull request to trigger the Gemini review workflow. The workflow is intentionally limited to PRs from the same repository (not forks).

## 3. Build APK

1. Open the **Actions** tab in the repository.
2. Select **Build Android APK** workflow.
3. Press **Run workflow** (or push to `main`).
4. When complete, open the run and download the `app-debug-apk` artifact.

## 4. Android project

- Java
- Android Gradle Plugin 8.7.3
- Compile SDK 35, minimum SDK 23
- Simple placeholder app screen


## Important

- GitHub Actions runs cloud builds; no PC is required after files are uploaded.
- APK is a debug build, not a release-signed production APK.
- The Gemini workflow comments on pull requests. It does not automatically apply changes or run commands suggested by Gemini.
- AI-generated code must still be reviewed and tested before merging.
