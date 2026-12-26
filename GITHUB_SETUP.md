# Publish to your GitHub account

1. Sign in at https://github.com/new.
2. Enter repository name: **documind-llm-rag**.
3. Choose **Public** (so the recruiter can open it).
4. Create an empty repository. Do not initialize it with a README.
5. Extract the supplied ZIP. Open the extracted `documind` folder in a terminal.
6. If Git is installed, run the following commands, replacing YOUR-USERNAME with your actual GitHub username:

```bash
git init
git add .
git commit -m "Build local LLM document assistant"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/documind-llm-rag.git
git push -u origin main
```

If Git asks for identity, configure your own name and email. If it asks for authentication, use GitHub's sign-in process (never share tokens in chat). Alternatively, use the empty repository's **uploading an existing file** option and upload the extracted project files, not the ZIP or virtual environment.

Copy the real repository URL from the browser once files are published, and paste it into the application along with the README's one-line description.

This project package was AI-assisted. Run it locally, review and customize it, and be transparent about assistance if asked.
