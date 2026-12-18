# Is the wiring right? Run after: source scripts/emulator-env.sh
PORT="${PORT:-9297}"
curl -sf --cacert "$HOME/.aws/emulator/$PORT/ca.pem" "https://127.0.0.1:$PORT/__admin/health" && echo "  <- emulator health"
aws sts get-caller-identity --query Account --output text | grep -q '^000000000000$' \
  && echo "OK: you are on the emulator (account 000000000000)" \
  || echo "STOP: this shell is NOT on the emulator"
