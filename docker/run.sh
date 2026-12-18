# macOS / Linux: build once, then start the emulator in a container.
# Linux only: add  --user "$(id -u):$(id -g)"  after  docker run
set -e
cd "$(dirname "$0")"
docker build -t aws-emulator .
mkdir -p ~/.aws/emulator
PORT=9297
docker run --rm --memory=2g --memory-swap=2g -p 127.0.0.1:$PORT:$PORT \
  -e HOME="$HOME" -v "$HOME/.aws/emulator:$HOME/.aws/emulator" \
  aws-emulator -p $PORT
