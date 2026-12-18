# Point this PowerShell window at AWS Emulator. Use:  . .\scripts\emulator-env.ps1
$port = 9297
Remove-Item Env:AWS_ACCESS_KEY_ID, Env:AWS_SECRET_ACCESS_KEY, Env:AWS_SESSION_TOKEN, Env:AWS_PROFILE, Env:NOTEBOX_REAL_AWS -ErrorAction SilentlyContinue
$env:AWS_ENDPOINT_URL = "https://127.0.0.1:$port"
$env:AWS_SHARED_CREDENTIALS_FILE = "$env:USERPROFILE\.aws\emulator\$port\emulator_credentials"
$env:AWS_CONFIG_FILE = "$env:USERPROFILE\.aws\emulator\$port\config"
$env:AWS_CA_BUNDLE = "$env:USERPROFILE\.aws\emulator\$port\ca.pem"
$env:AWS_EC2_METADATA_DISABLED = "true"
$env:AWS_DISABLE_HOST_PREFIX_INJECTION = "true"
$env:AWS_REGION = "us-east-1"
$env:AWS_DEFAULT_REGION = "us-east-1"
$env:NOTEBOX_BUCKET = "notebox-local"
Write-Host "This window now talks to AWS Emulator on $env:AWS_ENDPOINT_URL"
