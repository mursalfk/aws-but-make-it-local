# Part 4: prompts for your AI coding agent

The demo uses Kiro CLI (`kiro-cli`). Claude Code, Cursor or any agent that can run shell commands works too.
Each prompt takes the agent about 3 minutes.

## 0. Give your agent the emulator skill (do this at home)

Run this in a **fresh terminal**, not the one pointed at the emulator,
or it fails with `UnknownService`.

```bash
aws --version          # needs AWS CLI 2.35.0 or later
aws agent-toolkit add-skill --skill-name aws-emulator --agent kiro --region us-east-1
```

## 1. Check the wiring

Start the agent from Terminal 2 (the one where you ran the env script): `kiro-cli`

> The AWS Emulator is already running on port 9297, and this shell is pointed at it.
> Never use my real AWS credentials. Confirm with `aws sts get-caller-identity`
> that the account is 000000000000, then run pytest.

## 2. Extend

> Before you change anything, copy notebox.py and test_notebox.py into a folder
> named _backup. Then add a `delete ID` command to notebox.py that removes the note from S3 and
> DynamoDB. Add a test for it in test_notebox.py and run pytest against the emulator.

## 3. Break it (safely)

> Now try to break notebox. Write tests for: a bucket that does not exist,
> a note id that does not exist, and an empty note. Show me how each one fails
> today, then fix the code so each fails with a clear error. Run the tests again.

## 4. Report

> List every AWS operation the app now uses. Answer from the test runs in this
> session only, without running the full compatibility check. Did any return HTTP 501
> NotImplemented on the emulator? What do I still need to test on real AWS
> (for example IAM permissions) before I ship this?

Without the "only" line, Kiro may run the skill's full compatibility check. It is
thorough, but it took 32 minutes in our test. Run that one at home.

## 5. Put it back

> Restore notebox.py and test_notebox.py from _backup, delete _backup, and run pytest.

## Stuck or finished early?

- Compare your result with `solution/` (`cd solution && pytest -q`).
- Bonus: ask the agent to add a `search WORD` command using a DynamoDB scan filter.
