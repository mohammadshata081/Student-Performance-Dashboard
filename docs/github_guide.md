# Project Verification & GitHub Upload Guide

## 1. Verify Environment
To ensure everything is running smoothly and all dependencies are installed:

1.  **Check Python Version**:
    ```bash
    python --version
    ```
    *Should be Python 3.8 or higher.*

2.  **Verify Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *This ensures all required packages are present.*

3.  **Test Run**:
    ```bash
    python -m streamlit run app/main.py
    ```
    *If the app opens in your browser, the environment is correct.*

## 2. Upload to GitHub

Follow these commands in your terminal to upload the project.

### Step 1: Initialize Git
```bash
git init
```

### Step 2: Add Files
```bash
git add .
```

### Step 3: Commit Changes
```bash
git commit -m "Initial commit: Student Performance Dashboard"
```

### Step 4: Create Repository on GitHub
1.  Go to [GitHub.com](https://github.com) and log in.
2.  Click the **+** icon in the top right and select **New repository**.
3.  Name it `student-performance-dashboard`.
4.  Click **Create repository**.

### Step 5: Link and Push
Replace `YOUR_USERNAME` with your actual GitHub username.

```bash
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/student-performance-dashboard.git
git push -u origin main
```
