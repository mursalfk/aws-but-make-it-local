<p align="center">
  <img src="assets/banner.jpg" alt="AWS, But Make It Local: let your AI agent break things safely" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/90_MIN-HANDS_ON-FFD60A?style=for-the-badge&labelColor=111111" alt="90 min hands-on">
  <img src="https://img.shields.io/badge/AWS_ACCOUNT-NOT_NEEDED-FF5DA2?style=for-the-badge&labelColor=111111" alt="No AWS account needed">
  <img src="https://img.shields.io/badge/BILL-%240-2EC4B6?style=for-the-badge&labelColor=111111" alt="Bill: $0">
  <img src="https://img.shields.io/badge/AGENT-KIRO_CLI-3A86FF?style=for-the-badge&labelColor=111111" alt="Agent: Kiro CLI">
</p>

<h3 align="center">One tiny app. Two clouds. One AI agent let loose. Zero bills.</h3>

We run a small note app on **real AWS**, then run the exact same code on your laptop with
**AWS Emulator**, then hand the fake cloud to an **AI agent** and ask it to break things on purpose.

Built for **AWS Community Day Karachi**.

---

## 🗺️ The story: six chapters, one app

| # | Chapter | What happens | Who |
|:-:|---|---|---|
| **1** | 📄 **Meet notebox** | A tiny app, and what's inside it | Everyone |
| **2** | ☁️ **On AWS** | It runs for real and costs real money | Presenter demo |
| **3** | 🔥 **What breaks** | Why real AWS hurts for testing and for agents | Everyone |
| **4** | 💻 **Meet AWS Emulator** | AWS APIs on your laptop | Hands on |
| **5** | 🚫☁️ **No AWS** | Same app, zero account, zero bill | Hands on |
| **6** | 🐛 **Break it safely** | Tests, Kiro, and the honest limits | Hands on |

📊 **Slides:** [PDF](slides/AWS-But-Make-It-Local.pdf) · [PowerPoint](slides/AWS-But-Make-It-Local.pptx)
(install the fonts in `slides/fonts-to-install.zip` first: Archivo Black, Space Grotesk, Space Mono, all SIL Open Font License).

---

## 🎒 Your packing list (do this at home, about 15 min)

<img src="assets/packing-list.jpg" alt="Packing list: Docker Desktop, AWS Emulator, AWS CLI v2, Python, Git, Kiro CLI" width="100%">

| | Tool | Get it | Why |
|:-:|---|---|---|
| 🐳 | **Docker Desktop** | [docker.com/get-started](https://www.docker.com/get-started/) | Runs the emulator on macOS and Windows |
| 🧰 | **AWS Emulator** | [github.com/aws/aws-emulator](https://github.com/aws/aws-emulator) | The local AWS. Docker image, or the Linux package |
| ⌨️ | **AWS CLI v2** | [aws.amazon.com/cli](https://aws.amazon.com/cli/) | Version **2.35.0 or later** |
| 🐍 | **Python 3.9+** | [python.org/downloads](https://www.python.org/downloads/) | Plus pip and venv |
| 🌿 | **Git + an editor** | [git-scm.com](https://git-scm.com/) | VS Code, or whatever you love |
| 🤖 | **Kiro CLI** *(optional)* | [kiro.dev](https://kiro.dev) | Our agent for chapter 6 |

### 1. Get the repo

```bash
git clone https://github.com/mursalfk/aws-but-make-it-local && cd aws-but-make-it-local
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Get the emulator (once)

**macOS or Windows (Docker):**

```bash
cd docker && docker build -t aws-emulator .
```

> [!NOTE]
> Apple silicon: edit `docker/Dockerfile` and use `aws-emulator-aarch64.rpm`. The build takes about 2 minutes and 716 MB, so please don't leave it for the venue Wi-Fi.

**Linux (Debian/Ubuntu, amd64):**

```bash
curl -fsSLo aws-emulator.deb https://downloads.aws.com/aws-emulator/packages/aws-emulator/LTS/latest/aws-emulator_amd64.deb
sudo apt-get install -y ./aws-emulator.deb
```

**Linux (Amazon Linux / Fedora, x86_64):**

```bash
sudo dnf install -y https://downloads.aws.com/aws-emulator/packages/aws-emulator/LTS/latest/aws-emulator-x86_64.rpm
```

### 3. Optional: the agent

Install **Kiro CLI** (`kiro-cli`, sign in with Google, GitHub or Builder ID). Claude Code or Cursor work too.
Then install the emulator skill **in a fresh terminal**:

```bash
aws agent-toolkit add-skill --skill-name aws-emulator --agent kiro --region us-east-1
```

> [!WARNING]
> Never run this in a shell that points at the emulator. The CLI sends the download to your laptop and fails with `UnknownService`.
> The skill only installs for agents already on your PC. On Windows, if a command is "not recognized" right after installing, open a new terminal.

✅ **Checkpoint:** `docker --version`, `aws --version` and `python --version` all print a version.

---

## 📄 Chapter 1: meet notebox

`notebox.py` is about 80 lines. You type a note, it remembers it.

```
$ python notebox.py add "buy milk"
3f9a2c1e
$ python notebox.py list
3f9a2c1e buy milk
```

- The **note text** goes to **Amazon S3** as `3f9a2c1e.txt` (the filing cabinet).
- An **index row** goes to **DynamoDB**: id plus a 40-character preview (the index card box).
- **The trick:** `boto3.client("s3")` has no endpoint and no keys. boto3 reads them from your shell, so **one variable decides where it runs**.
- **The guard:** notebox refuses to run unless `AWS_ENDPOINT_URL` is set (emulator) or you said `NOTEBOX_REAL_AWS=1` out loud. No accidental AWS.

| Python (boto3) | AWS API | Same thing in the AWS CLI |
|---|---|---|
| `s3.create_bucket` | CreateBucket | `aws s3 mb s3://NAME` |
| `s3.put_object` | PutObject | `aws s3 cp f.txt s3://NAME/` |
| `db.create_table` | CreateTable | `aws dynamodb create-table` |
| waiter `table_exists` | DescribeTable | `aws dynamodb wait table-exists` |
| `db.put_item` | PutItem | `aws dynamodb put-item` |
| `db.scan` | Scan | `aws dynamodb scan` |

## ☁️ Chapter 2: on AWS (presenter demo)

The presenter runs notebox on a real account with `NOTEBOX_REAL_AWS=1`, shows the bucket and table in the console,
then cleans up with `scripts/cleanup-real-aws.sh`. **You just watch.** Real resources need real clean-up.

## 🔥 Chapter 3: what breaks

💸 the forgotten bill · 🌍 global S3 name clashes · 🧭 the wrong Region · 🔑 AWS keys in CI · 🐢 the slow loop · 🤖 an agent with your keys

---

## 💻 Chapter 4: meet AWS Emulator

<img src="assets/how-it-works.jpg" alt="One variable, AWS_ENDPOINT_URL, decides where your code talks" width="100%">

One HTTPS endpoint (`https://127.0.0.1:9297`), one fake account (`000000000000`), everything in memory.

**Terminal 1:** start it and leave it running.

```bash
aws-emulator                 # Linux
./docker/run.sh              # macOS (Docker)
.\docker\run.ps1             # Windows PowerShell (Docker)
```

**Terminal 2:** point your shell at it.

```bash
source scripts/emulator-env.sh        # Windows: . .\scripts\emulator-env.ps1
aws sts get-caller-identity           # "Account": "000000000000"
```

> [!TIP]
> Windows: run `Set-ExecutionPolicy -Scope Process Bypass -Force` first so PowerShell lets the scripts run (this window only).

| The script sets | So that |
|---|---|
| `AWS_ENDPOINT_URL` | every call goes to the emulator |
| `AWS_SHARED_CREDENTIALS_FILE`, `AWS_CONFIG_FILE` | it uses the emulator's fresh keys and config |
| `AWS_CA_BUNDLE` | the emulator's HTTPS certificate is trusted |
| `AWS_EC2_METADATA_DISABLED`, `AWS_DISABLE_HOST_PREFIX_INJECTION` | no real keys from EC2, host names stay on 127.0.0.1 |
| unsets `AWS_PROFILE` and your keys | your real credentials leave the room |

✅ **Checkpoint:** twelve zeros means you're on the emulator. Your own account number means **STOP**.

## 🚫☁️ Chapter 5: no AWS

```bash
python notebox.py setup
python notebox.py add "hello from no AWS"
python notebox.py list
aws s3 ls s3://notebox-local/
aws dynamodb scan --table-name notebox-notes
```

Not one line of `notebox.py` changed.

| | On AWS | No AWS |
|---|---|---|
| Code changed | | Nothing |
| Account | Real | `000000000000` |
| Cost | Real, until clean-up | **Zero** |
| Clean-up | Manual, or keep paying | `Ctrl+C` |
| Safe for an agent? | Only with care | **Yes. Break anything.** |

---

## 🐛 Chapter 6: break it safely

```bash
pytest -q        # 1 passed, no account
```

✍️ **Your turn:** write a test for an empty note.

Then start your agent **from Terminal 2** (so it inherits the emulator settings) and paste the prompts from
[`AGENT_PROMPTS.md`](AGENT_PROMPTS.md) one by one:

| | Prompt | Ask |
|:-:|---|---|
| 1 | **EXTEND** | Add a delete command with a test, run the tests on the emulator |
| 2 | **BREAK** | Missing bucket, unknown note id, empty note: show how it fails, then fix it |
| 3 | **REPORT** | Which AWS calls, any 501s, what still needs real AWS |

🔮 **Predict:** how many bugs will it find? Our run found **three, two of them silent**. The reference answer is in [`solution/`](solution/).

> [!CAUTION]
> Don't let the agent run the skill's full compatibility check during the workshop. It took 32 minutes in testing.

---

## 🛡️ Guardrails

- **Unset real credentials** first in every script and CI job.
- **Always set the endpoint.** Without it, code reaches real AWS with whatever keys it finds.
- **Guard in the app**, like notebox does.
- **Localhost only:** publish the Docker port on `127.0.0.1`, never `0.0.0.0`.

## 📏 The fine print

| ✅ A local pass proves | ❌ It does not prove |
|---|---|
| Your code makes valid API calls | Your IAM permissions are right |
| Create, read, update, delete flows work | Other Regions (CreateBucket location!) |
| Your error handling works | Global names: is `notebox-local` taken? |
| Your tests run in CI with no account | Performance, quotas and load |

Also: IAM and resource policies aren't evaluated, there's one account, state is in memory only, and unimplemented operations return HTTP 501 `NotImplemented`.

## 🏠 Take it home: CI

[`.github/workflows/test.yml`](.github/workflows/test.yml) installs AWS Emulator, waits for `/__admin/health`,
loads the env script and runs pytest on every push. **No AWS secrets in the repo.**

---

## 📦 What's in the box

```
notebox.py              the app: setup, add, list
test_notebox.py         one pytest: add a note, read it back
requirements.txt        boto3 + pytest
scripts/                emulator-env (.sh / .ps1), check.sh, cleanup-real-aws.sh
docker/                 Dockerfile + run scripts for macOS and Windows
AGENT_PROMPTS.md        the prompts for chapter 6
solution/               what a good agent run looks like
slides/                 the deck (PDF + PowerPoint) and its fonts
.github/workflows/      CI on the emulator, no AWS secrets
```

## 🔗 Links

- 📚 AWS Emulator docs: https://docs.aws.amazon.com/emulator/latest/userguide/
- 🧑‍💻 AWS Emulator source: https://github.com/aws/aws-emulator

---

<p align="center">
  Made with ☕ and zero AWS bills by <b>Mursal Furqan Kumbhar</b>, AI Systems Architect and AWS Community Builder<br>
  <a href="https://www.linkedin.com/in/mursalfurqan">LinkedIn</a> ·
  <a href="https://builder.aws.com/community/@mursalfk">AWS Builder Center</a> ·
  <a href="https://github.com/mursalfk">GitHub</a> ·
  <a href="https://mursalfk.vercel.app">Portfolio</a>
</p>
