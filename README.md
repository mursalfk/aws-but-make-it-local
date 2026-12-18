# AWS, But Make It Local
### Let Your AI Agent Break Things Safely

Hands-on workshop, 90 minutes. One small app runs on real AWS, then on your
laptop with **AWS Emulator**, then your AI coding agent extends it and breaks it
on the fake cloud. No AWS account needed.

## Slides

The workshop deck is in [`slides/`](slides/): a [PDF](slides/AWS-But-Make-It-Local.pdf) to read anywhere,
and the [PowerPoint](slides/AWS-But-Make-It-Local.pptx). If you open the PowerPoint, install the fonts in
`slides/fonts-to-install.zip` first (Archivo Black, Space Grotesk, Space Mono, all free under the SIL Open Font License).

## The app: notebox

`notebox.py` saves a note to S3 and indexes it in DynamoDB. It never mentions an
endpoint. boto3 reads `AWS_ENDPOINT_URL` from your shell, so one variable decides
where it runs. It also refuses to run with no endpoint set, so it cannot reach
real AWS by accident.

## Before the workshop (15 minutes, please do it at home)

1. Python 3.9+, AWS CLI v2 (2.35.0+ for Part 4), a code editor, git.
2. Install AWS Emulator:
   - **Linux (Debian/Ubuntu, amd64):**
     ```bash
     curl -fsSLo aws-emulator.deb https://downloads.aws.com/aws-emulator/packages/aws-emulator/LTS/latest/aws-emulator_amd64.deb
     sudo apt-get install -y ./aws-emulator.deb
     ```
   - **Linux (Amazon Linux / Fedora, x86_64):**
     `sudo dnf install -y https://downloads.aws.com/aws-emulator/packages/aws-emulator/LTS/latest/aws-emulator-x86_64.rpm`
   - **macOS or Windows:** install Docker, then build the image once:
     `cd docker && docker build -t aws-emulator .`
     (Apple silicon: edit `docker/Dockerfile` and use `aws-emulator-aarch64.rpm`.)
3. Get the code:
   ```bash
   git clone https://github.com/mursalfk/aws-but-make-it-local && cd aws-but-make-it-local
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Optional, for Part 4: an AI coding agent. The demo uses **Kiro CLI** (`kiro-cli`,
   sign in with Google, GitHub or Builder ID, from kiro.dev). Claude Code or Cursor work too.
   Install the agent first, then the emulator skill **in a fresh terminal**. It must not run in a shell that points
   at the emulator, or the CLI sends the download to your laptop and fails with `UnknownService`.
   ```bash
   aws agent-toolkit add-skill --skill-name aws-emulator --region us-east-1
   ```
   The skill only installs for agents already on your PC (add `--agent kiro` to target Kiro).
   Windows tip: if your agent's command is "not recognized" right after installing, open a new terminal.

## Part 2: run it on your laptop

Terminal 1, start the emulator and leave it running:

```bash
aws-emulator                 # Linux
./docker/run.sh              # macOS (Docker)
.\docker\run.ps1             # Windows PowerShell (Docker)
```

Terminal 2, point your shell at it and run the app.
Windows: first run `Set-ExecutionPolicy -Scope Process Bypass -Force` so PowerShell
lets the scripts run (this window only).

```bash
source scripts/emulator-env.sh       # Windows: . .\scripts\emulator-env.ps1
bash scripts/check.sh                # must say OK. Windows: aws sts get-caller-identity shows 000000000000
python notebox.py setup
python notebox.py add "hello from my laptop"
python notebox.py list
aws s3 ls s3://notebox-local/
aws dynamodb scan --table-name notebox-notes
```

## Part 3: test it

```bash
pytest -q
```

Your turn: add a test for an empty note.

## Part 4: let your agent break it

Start your agent **from Terminal 2**, so it inherits the emulator settings.
Open `AGENT_PROMPTS.md` and paste the prompts one by one.
A reference answer is in `solution/`.

## Take it home: CI

`.github/workflows/test.yml` runs the tests against AWS Emulator on every push,
with no AWS secrets in the repo.

## Limits to remember

- IAM and resource policies are not evaluated. Do not use it to test security.
- One account (000000000000). It does not separate resources by Region.
- Everything lives in memory and is gone when the emulator stops.
- Unimplemented operations return HTTP 501 `NotImplemented`.

## Links

- Docs: https://docs.aws.amazon.com/emulator/latest/userguide/
- Source: https://github.com/aws/aws-emulator
- Speaker: Mursal Furqan Kumbhar, linkedin.com/in/mursalfurqan
