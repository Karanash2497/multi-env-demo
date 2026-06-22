# Multi-Environment Pipeline — GitHub Actions Demo

A complete dev → staging → prod pipeline with a manual approval gate before prod.

---

## Pipeline Flow

```
push to main
     │
     ▼
┌─────────┐
│   CI    │  lint + pytest
└────┬────┘
     │ passes
     ▼
┌─────────┐
│   DEV   │  build image → push :dev-<sha> → deploy (auto)
└────┬────┘
     │ passes
     ▼
┌─────────────┐
│   STAGING   │  build image → push :staging-<sha> → deploy (auto)
└──────┬──────┘
       │ passes
       ▼
  ⏸ WAITING FOR APPROVAL  ← reviewer gets email from GitHub
       │ approved
       ▼
┌──────────┐
│   PROD   │  build image → push :prod-<sha> + :stable → deploy
└──────────┘
```

---

## Project Structure

```
.
├── app/main.py
├── tests/test_main.py
├── Dockerfile
├── requirements.txt
├── k8s/
│   ├── dev/deployment.yaml        # 1 replica
│   ├── staging/deployment.yaml    # 2 replicas
│   └── prod/deployment.yaml       # 3 replicas
└── .github/workflows/
    └── pipeline.yml
```

---

## ECR Image Tags per Environment

| Environment | Tags pushed |
|-------------|------------|
| DEV | `dev-<sha>`, `dev-latest` |
| STAGING | `staging-<sha>`, `staging-latest` |
| PROD | `prod-<sha>`, `prod-latest`, `stable` |

---

## Setup

### 1. Create ECR Repository

```bash
aws ecr create-repository \
  --repository-name multi-env-demo \
  --region ap-south-1
```

### 2. Add GitHub Secrets

**Settings → Secrets and variables → Actions:**

| Secret | Value |
|--------|-------|
| `AWS_ACCESS_KEY_ID` | IAM user access key |
| `AWS_SECRET_ACCESS_KEY` | IAM user secret key |

### 3. Create GitHub Environments (CRITICAL for approval gate)

Go to **Settings → Environments → New environment** and create three:

#### `dev`
- No protection rules needed

#### `staging`
- No protection rules needed

#### `prod`  ← This is where the approval gate lives
- Enable **Required reviewers**
- Add yourself (or your team) as a reviewer
- ✅ This is what makes the pipeline pause before prod

### 4. Update K8s manifests

Replace `<AWS_ACCOUNT_ID>` in all three `k8s/*/deployment.yaml` files with your actual AWS account ID.

### 5. Push to main

```bash
git init
git remote add origin https://github.com/<your-username>/multi-env-demo.git
git add .
git commit -m "Initial commit"
git push -u origin main
```

---

## How the Approval Gate Works

1. Pipeline runs CI → DEV → STAGING automatically
2. Before PROD, GitHub **pauses** the pipeline and sends an email to reviewers
3. Reviewer goes to the Actions tab → clicks **Review deployments** → **Approve**
4. PROD deploy proceeds

> If rejected, the pipeline stops and PROD is never touched.

---

## Run Locally

```bash
pip install -r requirements.txt
pytest tests/ -v
APP_ENV=dev python -m app.main
```
