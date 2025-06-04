# How to Deploy and Keep Your T20 Cricket Predictor Always Active on Render

## Quick Deployment Steps

### 1. Upload to GitHub
1. Create a new repository on GitHub
2. Upload all your project files including:
   - `main.py`
   - `render_requirements.txt`
   - `startup.sh`
   - `render.yaml`
   - `keep_alive.py`
   - All `src/` folders and files

### 2. Deploy on Render
1. Go to [render.com](https://render.com) and sign up
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Use these settings:
   - **Build Command**: `pip install -r render_requirements.txt`
   - **Start Command**: `./startup.sh`
   - **Environment**: Python 3

## Keeping Your App Always Active

### Solution 1: Built-in Keep-Alive (Recommended)
Your app now includes automatic keep-alive functionality that:
- Pings itself every 14 minutes
- Prevents the app from going to sleep
- Runs in the background automatically

### Solution 2: Upgrade to Paid Plan
- Render's paid plans ($7/month) don't have sleep functionality
- Your app stays active 24/7 automatically
- Best for production use

### Solution 3: External Ping Service
Use the included `external_ping_service.py`:

1. **Run locally**: 
   ```python
   python external_ping_service.py
   ```

2. **Deploy on another service**: Upload to Heroku, Railway, or another platform

3. **Use cron job services**:
   - [cron-job.org](https://cron-job.org)
   - [EasyCron](https://www.easycron.com)
   - Set to ping your app URL every 14 minutes

### Solution 4: UptimeRobot (Free External Monitoring)
1. Sign up at [uptimerobot.com](https://uptimerobot.com)
2. Add your Render app URL as a monitor
3. Set monitoring interval to 5 minutes
4. UptimeRobot will ping your app automatically

## Your App Configuration

Your app is now configured with:
- ✅ Automatic internal keep-alive service
- ✅ Proper Render deployment configuration
- ✅ All required dependencies
- ✅ Streamlit server settings optimized for Render

## Troubleshooting

### If app still goes inactive:
1. Check the logs in Render dashboard
2. Verify the keep-alive service is running
3. Consider using external ping service as backup
4. Upgrade to paid plan for guaranteed uptime

### App URL Structure:
Your deployed app will be available at:
`https://your-app-name.onrender.com`

## Performance Tips

1. **First load**: May take 30-60 seconds as it processes cricket data
2. **Subsequent loads**: Much faster due to caching
3. **Peak performance**: Best during active hours when app stays warm

Your T20 Cricket Predictor is now ready for deployment with automatic keep-alive functionality!