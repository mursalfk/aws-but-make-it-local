# solution/notebox.py
# One possible result of the Part 4 challenge: what a good agent run looks like.
# Adds: delete, empty-note check, unknown-id check.
import os
import sys
import uuid

import boto3
from botocore.exceptions import ClientError

BUCKET = os.environ.get("NOTEBOX_BUCKET", "notebox-local")
TABLE = os.environ.get("NOTEBOX_TABLE", "notebox-notes")


def _guard():
    if os.environ.get("AWS_ENDPOINT_URL") or os.environ.get("NOTEBOX_REAL_AWS") == "1":
        return
    sys.exit("notebox: AWS_ENDPOINT_URL is not set, so this would hit REAL AWS. "
             "Run: source scripts/emulator-env.sh (PowerShell: . .\\scripts\\emulator-env.ps1)")


_guard()
s3 = boto3.client("s3")
db = boto3.client("dynamodb")


class NoteNotFound(Exception):
    pass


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
    if not text or not text.strip():
        raise ValueError("note is empty")
    note_id = uuid.uuid4().hex[:8]
    s3.put_object(Bucket=BUCKET, Key=f"{note_id}.txt", Body=text.encode())
    db.put_item(
        TableName=TABLE,
        Item={"id": {"S": note_id}, "preview": {"S": text[:40]}},
    )
    return note_id


def notes():
    return db.scan(TableName=TABLE)["Items"]


def delete(note_id):
    try:
        db.delete_item(
            TableName=TABLE,
            Key={"id": {"S": note_id}},
            ConditionExpression="attribute_exists(id)",
        )
    except db.exceptions.ConditionalCheckFailedException:
        raise NoteNotFound(note_id) from None
    s3.delete_object(Bucket=BUCKET, Key=f"{note_id}.txt")


if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["help"]
    try:
        if cmd == "setup":
            setup()
            print("ready")
        elif cmd == "add":
            print(add(" ".join(args)))
        elif cmd == "list":
            for n in notes():
                print(n["id"]["S"], n["preview"]["S"])
        elif cmd == "delete":
            delete(args[0])
            print("deleted", args[0])
        else:
            print("usage: python notebox.py setup | add TEXT | list | delete ID")
    except (ValueError, NoteNotFound) as e:
        sys.exit(f"notebox: {type(e).__name__}: {e}")
