# Uploading this repository to GitHub

## Browser method

1. Sign in to GitHub and choose **New repository**.
2. Name it `ai-grid-schedule-risk-optimization`.
3. Do not initialize it with another README, license, or `.gitignore` because these files are already included.
4. Create the repository.
5. Choose **uploading an existing file**.
6. Drag the **contents** of this folder into the upload page and commit the files.

## Git command-line method

```bash
cd ai-grid-schedule-risk-optimization
git init
git add .
git commit -m "Initial public release"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-grid-schedule-risk-optimization.git
git push -u origin main
```

Before publishing, open `README.md` and replace `YOUR_USERNAME` if you add a repository URL.
