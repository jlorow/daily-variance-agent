@echo off
echo ==========================================
echo  Deploying Daily Variance Agent to Cloud Run
echo ==========================================
echo.

echo Step 1: Building Docker image...
"C:\Users\User\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd" builds submit --tag gcr.io/clickhousetrack/daily-variance-agent
if errorlevel 1 (
    echo BUILD FAILED
    exit /b 1
)

echo.
echo Step 2: Deploying to Cloud Run...
"C:\Users\User\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd" run deploy daily-variance-agent --image gcr.io/clickhousetrack/daily-variance-agent --platform managed --region us-central1 --allow-unauthenticated --set-env-vars="CLICKHOUSE_HOST=l6275fnrte.eu-central-1.aws.clickhouse.cloud" --set-env-vars="CLICKHOUSE_PORT=8443" --set-env-vars="CLICKHOUSE_USERNAME=default" --set-env-vars="CLICKHOUSE_PASSWORD=4EmXXyQraL.Vc" --set-env-vars="CLICKHOUSE_DATABASE=default" --set-env-vars="GOOGLE_CLOUD_PROJECT=clickhousetrack" --set-env-vars="GOOGLE_CLOUD_LOCATION=us-central1"
if errorlevel 1 (
    echo DEPLOY FAILED
    exit /b 1
)

echo.
echo ==========================================
echo  DEPLOYMENT COMPLETE
echo ==========================================
echo.
echo Your app is live at:
echo https://daily-variance-agent-398523315550.us-central1.run.app
echo.
pause