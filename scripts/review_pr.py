import os
import sys
from google import genai
from github import Github

def main():
    gemini_api_key = os.environ.get("GEMINI_API_KEY")
    github_token = os.environ.get("GITHUB_TOKEN")
    repo_name = os.environ.get("GITHUB_REPOSITORY")
    pr_number = os.environ.get("PR_NUMBER")

    if not all([gemini_api_key, github_token, repo_name, pr_number]):
        print("Missing required environment variables.")
        sys.exit(1)

    try:
        with open("pr_diff.txt", "r", encoding="utf-8") as f:
            diff_content = f.read().strip()
    except FileNotFoundError:
        print("No diff file found.")
        sys.exit(0)

    if not diff_content:
        print("No infrastructure changes detected in this PR.")
        sys.exit(0)

    client = genai.Client(api_key=gemini_api_key)
    
    prompt = f"""
    You are a Senior DevSecOps & Cloud Architect reviewing a Pull Request.
    Analyze the following git diff for Dockerfiles, Kubernetes manifests, or Terraform files.
    
    Focus strictly on:
    1. Security vulnerabilities (e.g., running as root, hardcoded secrets, overly permissive IAM/ports, :latest tags).
    2. Reliability & Performance (e.g., missing CPU/memory limits, missing healthchecks).
    3. Cost optimization.

    Format your response cleanly in Markdown with:
    - **Risk Level**: (Low / Medium / High)
    - **Issues Found**: Bullet points with exact line/config references.
    - **Recommended Fix**: Concrete code snippet showing how to fix it.

    Git Diff:
    ```diff
    {diff_content[:15000]} 
    ```
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    review_comment = f"## ?? AI DevSecOps PR Review\n\n{response.text}"

    gh = Github(github_token)
    repo = gh.get_repo(repo_name)
    pr = repo.get_pull(int(pr_number))
    pr.create_issue_comment(review_comment)
    print("Successfully posted AI review to PR!")

if __name__ == "__main__":
    main()
