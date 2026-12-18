# test_notebox.py
import notebox as nb


def test_add_and_list():
    nb.setup()
    note_id = nb.add("hello")
    obj = nb.s3.get_object(Bucket=nb.BUCKET, Key=f"{note_id}.txt")
    ids = [n["id"]["S"] for n in nb.notes()]
    assert obj["Body"].read() == b"hello"
    assert note_id in ids
