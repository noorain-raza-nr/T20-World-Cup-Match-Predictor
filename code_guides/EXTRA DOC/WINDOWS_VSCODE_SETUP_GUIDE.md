# Complete Windows VS Code Setup Guide for T20 Cricket Predictor

## Prerequisites

### 1. Install Required Software
- **Python 3.11+**: Download from [python.org](https://python.org)
- **VS Code**: Download from [code.visualstudio.com](https://code.visualstudio.com)
- **Git**: Download from [git-scm.com](https://git-scm.com)

### 2. Install VS Code Extensions
Open VS Code and install these extensions:
- Python (Microsoft)
- Python Extension Pack
- GitLens
- Git Graph

## Step 1: Set Up Project in VS Code

### 1.1 Clone or Download Project
```bash
# If you have the project locally, open it in VS Code
# File > Open Folder > Select your project folder
```

### 1.2 Create Virtual Environment
Open VS Code terminal (Ctrl + `) and run:
```bash
# Create virtual environment
python -m venv cricket_env

# Activate virtual environment (Windows)
cricket_env\Scripts\activate

# You should see (cricket_env) in your terminal prompt
```

### 1.3 Install Dependencies
```bash
# Install project dependencies
pip install -r dependencies.txt

# Or if dependencies.txt doesn't work, install manually:
pip install streamlit pandas numpy scikit-learn matplotlib seaborn plotly requests xgboost
```

## Step 2: Configure VS Code for Python

### 2.1 Select Python Interpreter
1. Press `Ctrl + Shift + P`
2. Type "Python: Select Interpreter"
3. Choose the interpreter from your virtual environment:
   `.\cricket_env\Scripts\python.exe`

### 2.2 Create VS Code Configuration
Create `.vscode/settings.json` in your project root:
```json
{
    "python.defaultInterpreterPath": "./cricket_env/Scripts/python.exe",
    "python.terminal.activateEnvironment": true,
    "files.associations": {
        "*.py": "python"
    },
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true
}
```

### 2.3 Create Launch Configuration
Create `.vscode/launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Run Streamlit App",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/cricket_env/Scripts/streamlit",
            "args": ["run", "main.py"],
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}"
        }
    ]
}
```

## Step 3: Run the Application

### 3.1 Test Local Setup
```bash
# Make sure virtual environment is activated
cricket_env\Scripts\activate

# Run the Streamlit app
streamlit run main.py
```

The app should open in your browser at `http://localhost:8501`

### 3.2 Debug Mode in VS Code
1. Press `F5` or go to Run > Start Debugging
2. Select "Run Streamlit App" configuration
3. App will start with debugging capabilities

## Step 4: Prepare for GitHub

### 4.1 Initialize Git Repository
```bash
# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: T20 Cricket Predictor"
```

### 4.2 Create .gitignore File
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
cricket_env/
venv/
ENV/

# VS Code
.vscode/settings.json

# Data files (if large)
data/cricket_data/raw/
*.csv
*.json

# Streamlit
.streamlit/secrets.toml

# OS
.DS_Store
Thumbs.db
```

## Step 5: Push to GitHub

### 5.1 Create GitHub Repository
1. Go to [github.com](https://github.com)
2. Click "New repository"
3. Name it: `t20-cricket-predictor`
4. Make it public
5. Don't initialize with README (you already have files)

### 5.2 Connect Local Repository to GitHub
```bash
# Add GitHub remote
git remote add origin https://github.com/YOUR_USERNAME/t20-cricket-predictor.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### 5.3 Verify Upload
- Check your GitHub repository
- Ensure all files are uploaded except those in .gitignore

## Step 6: Deploy to Render

### 6.1 Create Render Account
1. Go to [render.com](https://render.com)
2. Sign up with GitHub account
3. Authorize Render to access your repositories

### 6.2 Create Web Service
1. Click "New +" → "Web Service"
2. Connect your `t20-cricket-predictor` repository
3. Configure deployment settings:
   - **Name**: `t20-cricket-predictor`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r render_requirements.txt`
   - **Start Command**: `./startup.sh`

### 6.3 Environment Variables (if needed)
If your app uses API keys, add them in Render:
1. Go to Environment tab
2. Add environment variables:
   - `CRICKET_API_KEY` (if using cricket API)
   - Any other secrets your app needs

### 6.4 Deploy
1. Click "Create Web Service"
2. Wait for deployment (5-10 minutes)
3. Your app will be available at: `https://t20-cricket-predictor.onrender.com`

## Step 7: Keep App Active on Render

Your app includes automatic keep-alive functionality that prevents it from sleeping on Render's free tier.

### Monitor Deployment
- Check Render logs for any errors
- Test all features of your deployed app
- Monitor performance and uptime

## Troubleshooting

### Common Issues:

1. **Virtual Environment Not Working**
   ```bash
   # Delete and recreate
   rmdir /s cricket_env
   python -m venv cricket_env
   cricket_env\Scripts\activate
   ```

2. **Dependencies Installation Fails**
   ```bash
   # Update pip first
   python -m pip install --upgrade pip
   pip install -r dependencies.txt
   ```

3. **Git Push Fails**
   ```bash
   # Check remote URL
   git remote -v
   # Re-add if incorrect
   git remote set-url origin https://github.com/YOUR_USERNAME/t20-cricket-predictor.git
   ```

4. **Render Deployment Fails**
   - Check Render logs in dashboard
   - Verify all files are in GitHub repository
   - Ensure `render_requirements.txt` and `startup.sh` are present

## Next Steps

1. **Test Locally**: Ensure everything works in VS Code
2. **Push to GitHub**: Upload your code
3. **Deploy to Render**: Make it publicly accessible
4. **Share**: Send the Render URL to others

Your T20 Cricket Predictor is now ready for development, version control, and deployment!