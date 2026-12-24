# ?? AI DevSecOps & IaC PR Reviewer

An automated, zero-cost CI/CD Pull Request auditor that detects security vulnerabilities, reliability gaps, and cost inefficiencies in Infrastructure-as-Code (`Dockerfile`, Kubernetes `.yaml`, and Terraform `.tf`) before code is merged.

## ??? Architecture

```mermaid
flowchart LR
    A[Developer Opens PR] --> B[GitHub Actions Runner]
    B --> C[Extract IaC Git Diff]
    C --> D[Python Auditor + Gemini 3.5 Flash-Lite]
    D --> E[Post Markdown Security & Cost Review on PR]


Set-Content -Path "README.md" -Value @'
# ?? AI DevSecOps & IaC PR Reviewer

An automated, zero-cost CI/CD Pull Request reviewer built with **GitHub Actions**, **Python**, and the **Gemini API** (`gemini-3.5-flash-lite`).

Whenever a Pull Request modifies a `Dockerfile`, Kubernetes `.yaml`, or Terraform `.tf` file, the workflow extracts the git diff, audits it for security and cost issues, and posts a hardened fix directly on the PR.

## ?? Live Demo Result
?? **[Click here to view the live AI review on Pull Request #1](https://github.com)**

In that PR, the bot automatically caught:
- Unpinned `python:latest` base image tag
- Hardcoded `AWS_SECRET_ACCESS_KEY`
- Container running as `root` by default
- Broken Docker layer caching (`COPY . .` before `pip install`)

## ?? How It Works
1. **Trigger:** GitHub Actions runs on `pull_request` events touching infrastructure files.
2. **Diff Extraction:** Captures the exact `git diff` against `main`.
3. **AI Audit:** `scripts/review_pr.py` sends the diff to Gemini 3.5 Flash-Lite with DevSecOps guardrails.
4. **PR Comment:** Uses `PyGithub` to post the risk assessment and recommended code fix directly into the PR thread.
