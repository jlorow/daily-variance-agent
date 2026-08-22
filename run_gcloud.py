import subprocess
import sys

cmd = [
    r"C:\Users\User\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd",
    "run", "deploy", "daily-variance-agent",
    "--image", "gcr.io/clickhousetrack/daily-variance-agent",
    "--platform", "managed",
    "--region", "us-central1",
    "--allow-unauthenticated",
    "--set-env-vars=CLICKHOUSE_HOST=l6275fnrte.eu-central-1.aws.clickhouse.cloud",
    "--set-env-vars=CLICKHOUSE_PORT=8443",
    "--set-env-vars=CLICKHOUSE_USERNAME=default",
    "--set-env-vars=CLICKHOUSE_PASSWORD=4EmXXyQraL.Vc",
    "--set-env-vars=CLICKHOUSE_DATABASE=default",
    "--set-env-vars=GOOGLE_CLOUD_PROJECT=clickhousetrack",
    "--set-env-vars=GOOGLE_CLOUD_LOCATION=us-central1",
]

result = subprocess.run(cmd, capture_output=False, text=True)
sys.exit(result.returncode)