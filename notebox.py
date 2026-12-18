# notebox.py
# A tiny app: each note goes to S3 as a file, and an index entry goes to DynamoDB.
# There is no endpoint, credential or emulator setting in this file.
# boto3 reads AWS_ENDPOINT_URL and the credential settings from your shell.
import os
import sys
import uuid

import boto3
from botocore.exceptions import ClientError

BUCKET = os.environ.get("NOTEBOX_BUCKET", "notebox-local")
TABLE = os.environ.get("NOTEBOX_TABLE", "notebox-notes")


def _guard():
    """Break things safely: refuse to touch real AWS unless you say so."""
    if os.environ.get("AWS_ENDPOINT_URL"):
        return
    if os.environ.get("NOTEBOX_REAL_AWS") == "1":
        return
    sys.exit(
        "notebox: AWS_ENDPOINT_URL is not set, so this would hit REAL AWS.\n"
        "  Local run:  source scripts/emulator-env.sh      (PowerShell: . .\\scripts\\emulator-env.ps1)\n"
        "  Real AWS:   export NOTEBOX_REAL_AWS=1          (PowerShell: $env:NOTEBOX_REAL_AWS=\"1\")\n"
        "              only if you mean it"
    )


_guard()
s3 = boto3.client("s3")
db = boto3.client("dynamodb")


def setup():
    try:
        s3.create_bucket(Bucket=BUCKET)
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "BucketAlreadyExists":
            # The name is taken. Only carry on if the bucket is ours.
            try:
                s3.head_bucket(Bucket=BUCKET)
            except ClientError:
                sys.exit(f"notebox: bucket {BUCKET} belongs to another account. "
                         "Pick another NOTEBOX_BUCKET.")
        elif code != "BucketAlreadyOwnedByYou":
            raise
    try:
        db.create_table(
            TableName=TABLE,
            AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
            KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
            BillingMode="PAY_PER_REQUEST",
        )
    except db.exceptions.ResourceInUseException:
        pass
    db.get_waiter("table_exists").wait(TableName=TABLE)


def add(text):
    note_id = uuid.uuid4().hex[:8]
    s3.put_object(Bucket=BUCKET, Key=f"{note_id}.txt", Body=text.encode())
    db.put_item(
        TableName=TABLE,
        Item={"id": {"S": note_id}, "preview": {"S": text[:40]}},
    )
    return note_id


def notes():
    return db.scan(TableName=TABLE)["Items"]


if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["help"]
    if cmd == "setup":
        setup()
        print("ready")
    elif cmd == "add":
        print(add(" ".join(args)))
    elif cmd == "list":
        for n in notes():
            print(n["id"]["S"], n["preview"]["S"])
    else:
        print("usage: python notebox.py setup | add TEXT | list")
