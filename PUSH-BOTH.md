# Push to GitHub and GitLab

This repo is already set up with **GitLab** as `origin`.

## 1. Create a GitHub repo (if you don't have one)

- Go to [GitHub's new repository page](https://github.com/new)
- Create a new repository (e.g. `28441830` or `proactive`). Do **not** add a README, .gitignore, or license so the repo is empty.
- Copy the repo URL, e.g. `https://github.com/YOUR_USERNAME/REPO_NAME.git`

## 2. Add GitHub as a remote

Run (replace with your GitHub repo URL):

```bash
git remote add github https://github.com/YOUR_USERNAME/REPO_NAME.git
```

## 3. Commit untracked files (optional)

You have untracked files (`.gitignore`, `openmemory.md`). To include them:

```bash
git add .gitignore openmemory.md
git commit -m "Add .gitignore and openmemory.md"
```

## 4. Push to both remotes

```bash
# Push to GitLab (existing origin)
git push -u origin main

# Push to GitHub
git push -u github main
```

## 5. Future pushes

Push to both in one go:

```bash
git push origin main && git push github main
```

Or set up one branch to track both (push to origin, then github):

```bash
git push origin main
git push github main
```

## Remotes summary

|Remote|URL (current)|
|------|-------------|
|`origin`|GitLab: `https://gitlab.com/gitlab-ai-hackathon/participants/28441830.git`|
|`github`|Add with step 2 above|
