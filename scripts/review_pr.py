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
        diff_content = ""

    try:
        with open("trivy_report.txt", "r", encoding="utf-8") as f:
            trivy_content = f.read().strip()
    except FileNotFoundError:
        trivy_content = "No Trivy scan report generated."

    if not diff_content and "No Trivy" in trivy_content:
        print("No infrastructure changes or scan results to review.")
        sys.exit(0)

    client = genai.Client(api_key=gemini_api_key)
    
    prompt = f"""
    You are a Senior DevSecOps & Cloud Architect reviewing a Pull Request.
    You are given TWO inputs:
    1. A Git Diff of Infrastructure-as-Code files (Dockerfiles, Kubernetes YAML, or Terraform).
    2. Output from Aqua Trivy (a deterministic container vulnerability scanner).

    Analyze both inputs and focus on:
    1. Security vulnerabilities & CVEs (explain any High/Critical CVEs from Trivy plus config issues like root user, hardcoded secrets, :latest tags).
    2. Reliability & Performance (healthchecks, resource limits, layer caching).
    3. Cost optimization.

    Format your response cleanly in Markdown with:
    - **Risk Level**: (Low / Medium / High)
    - **Static Scanner (Trivy) Summary**: Brief summary of CVE findings (or confirm 0 High/Critical CVEs found).
    - **Code & Config Issues Found**: Bullet points with exact line/config references.
    - **Recommended Fix**: Concrete code snippet showing how to fix the issues.

    Git Diff:
    ```diff
    {diff_content[:12000]}
    ```

    Trivy Vulnerability Scan Output:
    ```text
    {trivy_content[:6000]}
    ```
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    review_comment = f"## 🤖 Hybrid DevSecOps PR Review (Trivy + Gemini)\n\n{response.text}"

    gh = Github(github_token)
    repo = gh.get_repo(repo_name)
    pr = repo.get_pull(int(pr_number))
    pr.create_issue_comment(review_comment)
    print("Successfully posted Hybrid DevSecOps review to PR!")

if __name__ == "__main__":
    main()