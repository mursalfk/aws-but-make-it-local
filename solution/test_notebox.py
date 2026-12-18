# solution/test_notebox.py
# Run from the solution folder:  cd solution && pytest -q
import pytest
from botocore.exceptions import ClientError

import notebox as nb


@pytest.fixture(autouse=True, scope="module")
def ready():
    nb.setup()


def test_add_and_list():
    note_id = nb.add("hello")
    obj = nb.s3.get_object(Bucket=nb.BUCKET, Key=f"{note_id}.txt")
    assert obj["Body"].read() == b"hello"
    assert note_id in [n["id"]["S"] for n in nb.notes()]


def test_delete_removes_file_and_index():
    note_id = nb.add("bye")
    nb.delete(note_id)
    assert note_id not in [n["id"]["S"] for n in nb.notes()]
    with pytest.raises(ClientError) as e:
        nb.s3.head_object(Bucket=nb.BUCKET, Key=f"{note_id}.txt")
    assert e.value.response["Error"]["Code"] in ("404", "NoSuchKey")


def test_break_unknown_id():
    with pytest.raises(nb.NoteNotFound):
        nb.delete("doesnotexist")


def test_break_empty_note():
    with pytest.raises(ValueError):
        nb.add("   ")


def test_break_missing_bucket(monkeypatch):
    monkeypatch.setattr(nb, "BUCKET", "notebox-bucket-that-does-not-exist")
    with pytest.raises(ClientError) as e:
        nb.add("lost")
    assert e.value.response["Error"]["Code"] == "NoSuchBucket"
