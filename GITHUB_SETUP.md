# GitHub Setup & Push Instructions

## Option 1: Create New GitHub Repository (Recommended)

### Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Fill in:
   - **Repository name**: `weather-mcp-server` (or `databricks-weather-homework`)
   - **Description**: "Weather-Prediction MCP Server for Databricks Agent Bricks - Homework Submission"
   - **Visibility**: Public (so instructor can access it)
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
3. Click **Create repository**

### Step 2: Note Your Repository URL

After creation, GitHub will show you the repository URL:
```
https://github.com/saimoom026/weather-mcp-server.git
```
**Copy this URL** - you'll need it below.

### Step 3: Create Personal Access Token (PAT)

GitHub requires a token instead of password for pushing:

1. Go to https://github.com/settings/tokens
2. Click **Generate new token** → **Generate new token (classic)**
3. Fill in:
   - **Note**: "Databricks Weather MCP Server"
   - **Expiration**: 30 days (or longer)
   - **Scopes**: Check `repo` (full control of private repositories)
4. Click **Generate token**
5. **COPY THE TOKEN NOW** (you won't see it again!)
   - Format: `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

### Step 4: Push to GitHub

Run these commands in a notebook cell:

```bash
cd /Workspace/Users/saimoom_026@yahoo.com/weather-mcp-server

# Add your GitHub repository as remote
git remote add origin https://github.com/saimoom026/weather-mcp-server.git

# Push to GitHub (you'll be prompted for credentials)
git push -u origin main

# When prompted:
# Username: saimoom026
# Password: <paste your PAT token here>
```

**Alternative: Push with token in URL (no prompt)**
```bash
cd /Workspace/Users/saimoom_026@yahoo.com/weather-mcp-server

# Replace YOUR_PAT_TOKEN with your actual token
git remote add origin https://YOUR_PAT_TOKEN@github.com/saimoom026/weather-mcp-server.git

git push -u origin main
```

---

## Option 2: Use Existing Repository

If you already have a repository:

```bash
cd /Workspace/Users/saimoom_026@yahoo.com/weather-mcp-server

# Add remote (replace with your actual repo URL)
git remote add origin https://github.com/saimoom026/YOUR-REPO-NAME.git

# Push to main branch
git push -u origin main

# OR push to a specific branch
git checkout -b weather-homework
git push -u origin weather-homework
```

---

## Verify Push Was Successful

After pushing, visit your repository URL in a browser:
```
https://github.com/saimoom026/weather-mcp-server
```

You should see:
- ✅ All 11 files listed
- ✅ README.md displayed on the main page
- ✅ Green commit indicator showing "Initial commit: Weather-Prediction MCP Server + Agent"

---

## Troubleshooting

### "remote: Repository not found"
- Check repository URL is correct
- Make sure repository exists on GitHub
- Verify you have access to the repository

### "Authentication failed"
- Make sure you're using PAT token, not password
- Check token has `repo` scope
- Verify token hasn't expired

### "Updates were rejected because the remote contains work"
- Repository was initialized with README/license
- Use: `git pull origin main --allow-unrelated-histories` then `git push`

---

## Next Steps After Push

Once pushed to GitHub:

1. ✅ **GitHub repository URL**: `https://github.com/saimoom026/weather-mcp-server`
2. ⏳ **Deploy Databricks App** (see DEPLOYMENT.md)
3. ⏳ **Create Agent Bricks agent** (see DEPLOYMENT.md)
4. ⏳ **Get screenshots** (see DEPLOYMENT.md)

Then you'll have a complete submission package!
