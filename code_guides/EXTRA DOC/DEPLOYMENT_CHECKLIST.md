# T20 Cricket Predictor - Complete Deployment Checklist

## ✅ Windows VS Code Setup

### Prerequisites
- [ ] Python 3.11+ installed
- [ ] VS Code installed  
- [ ] Git installed
- [ ] GitHub account created

### Local Development Setup
1. **Open project in VS Code**
   - Open VS Code
   - File > Open Folder > Select project directory

2. **Set up Python environment** (Run these in VS Code terminal)
   ```bash
   # Double-click setup_windows.bat OR run manually:
   python -m venv cricket_env
   cricket_env\Scripts\activate
   pip install -r dependencies.txt
   ```

3. **Configure VS Code**
   - Press Ctrl+Shift+P
   - Type "Python: Select Interpreter"
   - Select: `.\cricket_env\Scripts\python.exe`

4. **Test local app**
   ```bash
   # Double-click run_app.bat OR run manually:
   cricket_env\Scripts\activate
   streamlit run main.py
   ```
   - App opens at: http://localhost:8501

## ✅ GitHub Repository Setup

### Initialize Repository
```bash
# In VS Code terminal:
git init
git add .
git commit -m "Initial commit: T20 Cricket Predictor"
```

### Create GitHub Repository
1. Go to github.com
2. Click "New repository"
3. Repository name: `t20-cricket-predictor`
4. Make it Public
5. Don't initialize with README

### Push to GitHub
```bash
# Replace YOUR_USERNAME with your GitHub username
git remote add origin https://github.com/YOUR_USERNAME/t20-cricket-predictor.git
git branch -M main
git push -u origin main
```

### Verify Upload
- [ ] Check repository on GitHub
- [ ] Ensure all files uploaded except .gitignore items

## ✅ Render Deployment

### Create Render Account
1. Go to render.com
2. Sign up with GitHub account
3. Authorize GitHub access

### Deploy Web Service
1. **Create Service**
   - Click "New +" → "Web Service"
   - Connect GitHub repository: `t20-cricket-predictor`

2. **Configure Deployment**
   - **Name**: `t20-cricket-predictor`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r render_requirements.txt`
   - **Start Command**: `./startup.sh`
   - **Auto-Deploy**: Yes

3. **Environment Variables** (if needed)
   - Add any API keys your app requires
   - Example: `CRICKET_API_KEY` if using external cricket data

4. **Deploy**
   - Click "Create Web Service"
   - Wait 5-10 minutes for deployment
   - App URL: `https://t20-cricket-predictor.onrender.com`

## ✅ Required Files Checklist

### Core Application Files
- [x] `main.py` - Main Streamlit application
- [x] `src/` - Source code directory with models
- [x] All Python modules and dependencies

### Deployment Configuration
- [x] `render_requirements.txt` - Python dependencies for Render
- [x] `startup.sh` - Render startup script
- [x] `render.yaml` - Render service configuration
- [x] `keep_alive.py` - Auto keep-alive functionality

### Development Files
- [x] `.vscode/settings.json` - VS Code Python configuration
- [x] `.vscode/launch.json` - VS Code debug configuration
- [x] `.gitignore` - Git ignore rules
- [x] `setup_windows.bat` - Windows setup script
- [x] `run_app.bat` - Windows run script

### Documentation
- [x] `WINDOWS_VSCODE_SETUP_GUIDE.md` - Complete setup guide
- [x] `RENDER_DEPLOYMENT_GUIDE.md` - Render deployment details
- [x] `DEPLOYMENT_CHECKLIST.md` - This checklist

## ✅ Testing Checklist

### Local Testing
- [ ] App runs without errors on Windows
- [ ] All predictions work correctly
- [ ] Data loads properly
- [ ] UI displays correctly

### GitHub Testing
- [ ] Repository accessible
- [ ] All required files present
- [ ] No sensitive data exposed

### Render Testing
- [ ] Deployment succeeds
- [ ] App accessible via public URL
- [ ] All features work on deployed version
- [ ] Keep-alive prevents sleep

## 🚀 Quick Start Commands

### Windows Setup (First Time)
```bash
# Double-click or run in Command Prompt:
setup_windows.bat
```

### Run App Locally
```bash
# Double-click or run:
run_app.bat
```

### GitHub Commands
```bash
# Add changes and push
git add .
git commit -m "Your commit message"
git push
```

## 📱 Access Your App

### Local Development
- URL: http://localhost:8501

### Live Deployment
- URL: https://YOUR_APP_NAME.onrender.com
- Replace YOUR_APP_NAME with your actual Render app name

## 🔧 Troubleshooting

### Common Windows Issues
1. **Python not found**: Install Python 3.11+ from python.org
2. **Virtual environment fails**: Run as Administrator
3. **Dependencies fail**: Update pip with `python -m pip install --upgrade pip`

### Git Issues
1. **Push fails**: Check GitHub username/token
2. **Remote issues**: Verify repository URL

### Render Issues
1. **Build fails**: Check Render logs in dashboard
2. **App crashes**: Verify all files in GitHub
3. **Slow start**: Normal for first load (cricket data processing)

## ✨ Success Indicators

### Local Success
- App opens in browser
- Predictions generate results
- No Python errors in terminal

### Deployment Success
- GitHub shows all files
- Render deployment completes
- Public URL accessible
- App functions correctly online

Your T20 Cricket Predictor is now ready for development and deployment!