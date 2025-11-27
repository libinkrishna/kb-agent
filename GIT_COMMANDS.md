# 📦 Git Commands - Ready to Copy & Paste

## 🎯 Quick Start (All in One)

Replace `YOUR_GITHUB_USERNAME` with your actual GitHub username:

```bash
cd /Users/libin/Documents/kb-agent

# Set variables
REPO_NAME="kb-agent"
GITHUB_USERNAME="YOUR_GITHUB_USERNAME"  # ← REPLACE THIS

# Initialize repository
git init

# Stage all files
git add .

# Create initial commit
git commit -m "Initial commit: Knowledge Base RAG Agent

- Streamlit-based RAG application for document Q&A
- Supports PDF, TXT, MD document ingestion
- Chroma DB vector storage with OpenAI embeddings
- Retrieval-augmented generation with configurable LLM models
- Source attribution and confidence scoring
- Automated test suite included
- Sample documents and architecture diagram included"

# Add remote and push
git remote add origin https://github.com/${GITHUB_USERNAME}/${REPO_NAME}.git
git branch -M main
git push -u origin main
```

---

## 📋 Step-by-Step Commands

### Step 1: Initialize Repository

```bash
cd /Users/libin/Documents/kb-agent
git init
```

### Step 2: Verify Files to Commit

```bash
git status
```

### Step 3: Stage All Files

```bash
git add .
```

### Step 4: Create Initial Commit

```bash
git commit -m "Initial commit: Knowledge Base RAG Agent

- Streamlit-based RAG application for document Q&A
- Supports PDF, TXT, MD document ingestion
- Chroma DB vector storage with OpenAI embeddings
- Retrieval-augmented generation with configurable LLM models
- Source attribution and confidence scoring
- Automated test suite included
- Sample documents and architecture diagram included"
```

### Step 5: Add Remote Origin

```bash
REPO_NAME="kb-agent"
GITHUB_USERNAME="YOUR_GITHUB_USERNAME"  # ← REPLACE THIS
git remote add origin https://github.com/${GITHUB_USERNAME}/${REPO_NAME}.git
```

### Step 6: Push to GitHub

```bash
git branch -M main
git push -u origin main
```

---

## 🔄 Future Updates

```bash
git add .
git commit -m "Your update message"
git push
```

---

## 🛠️ Optional: Create Repo via GitHub CLI

```bash
REPO_NAME="kb-agent"
gh repo create ${REPO_NAME} \
  --public \
  --description "Knowledge Base RAG Agent - Document Q&A with retrieval-augmented generation" \
  --source=. \
  --remote=origin \
  --push
```

---

## 🔒 Security Check (Before Pushing)

```bash
# Verify no secrets in staged files
git grep -i "sk-" --cached || echo "✅ No API keys found"
git grep -E "(api_key|secret|password|token)" --cached || echo "✅ No secrets found"
```

---

