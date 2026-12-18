# Presenter only: remove the Part 1 resources from the REAL account.
: "${NOTEBOX_BUCKET:?set NOTEBOX_BUCKET to your real bucket name}"
aws s3 rb "s3://$NOTEBOX_BUCKET" --force
aws dynamodb delete-table --table-name notebox-notes
