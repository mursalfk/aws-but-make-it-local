# Windows PowerShell: build once, then start the emulator in a container.
Set-Location $PSScriptRoot
docker build -t aws-emulator .
New-Item -ItemType Directory -Force "$env:USERPROFILE\.aws\emulator" | Out-Null
$port = 9297
docker run --rm --memory=2g --memory-swap=2g -p "127.0.0.1:${port}:${port}" `
  -v "$env:USERPROFILE\.aws\emulator:/home/emulator/.aws/emulator" `
  aws-emulator -p $port
