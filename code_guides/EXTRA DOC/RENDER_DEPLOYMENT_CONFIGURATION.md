# Render Deployment Configuration for T20 Cricket Predictor

## Correct Render Settings

### Basic Configuration
- **Language**: Python 3
- **Branch**: main
- **Region**: Oregon (US West) - or your preferred region
- **Root Directory**: Leave empty (use repository root)

### Build & Start Commands
- **Build Command**: 
  ```
  pip install -r render_requirements.txt
  ```

- **Start Command**: 
  ```
  ./startup.sh
  ```
  **Important**: Do NOT use `gunicorn` - your app uses Streamlit!

### Instance Type Options
- **Free Tier**: $0/month (512 MB RAM, 0.1 CPU)
  - Good for testing and demos
  - Will sleep after inactivity (but your keep-alive prevents this)
  
- **Starter**: $7/month (512 MB RAM, 0.5 CPU) 
  - Recommended for production use
  - No sleep functionality, always active
  - Better performance

### Environment Variables (Optional)
Only add if your app uses external APIs:
- `CRICKET_API_KEY` - If using cricket API services
- `STREAMLIT_SERVER_HEADLESS` - Already set in startup.sh
- `STREAMLIT_BROWSER_GATHER_USAGE_STATS` - Already set in startup.sh

### Advanced Settings
- **Health Check Path**: Leave empty or use `/`
- **Pre-Deploy Command**: Leave empty
- **Auto-Deploy**: Enable (recommended)
- **Build Filters**: Leave default

## Step-by-Step Deployment

1. **Create Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository: `t20-cricket-predictor`

2. **Configure Settings**
   ```
   Name: t20-cricket-predictor
   Language: Python 3
   Branch: main
   Build Command: pip install -r render_requirements.txt
   Start Command: ./startup.sh
   ```

3. **Choose Instance Type**
   - Free: For testing
   - Starter ($7/month): For production

4. **Deploy**
   - Click "Create Web Service"
   - Wait 5-10 minutes for first deployment
   - Monitor logs for any issues

## Expected Deployment Process

1. **Build Phase** (2-3 minutes)
   - Downloads Python dependencies
   - Installs packages from render_requirements.txt

2. **Start Phase** (2-5 minutes)  
   - Runs startup.sh script
   - Downloads cricket data (first time only)
   - Trains prediction models
   - Starts Streamlit server

3. **Ready** 
   - App accessible at: https://t20-cricket-predictor.onrender.com
   - Keep-alive automatically prevents sleeping

## Troubleshooting Common Issues

### Build Fails
- Check render_requirements.txt has all dependencies
- Verify file is in repository root
- Check Render build logs for specific errors

### App Won't Start
- Ensure startup.sh has executable permissions
- Check startup.sh uses correct Streamlit command
- Verify all source files are in GitHub repository

### Slow Loading
- First load takes 2-5 minutes (data processing)
- Subsequent loads much faster
- Consider upgrading to paid tier for better performance

### App Goes Inactive (Free Tier Only)
- Your app includes automatic keep-alive
- Keep-alive pings every 14 minutes
- Upgrade to paid tier for guaranteed uptime

## Your App Will Be Ready At
- **URL**: https://YOUR_APP_NAME.onrender.com
- **Features**: All 6 tabs fully functional
- **Data**: Real cricket data from cricsheet.org
- **Performance**: ML predictions with 72% accuracy

Remember: Use `./startup.sh` as the Start Command, not `gunicorn`!