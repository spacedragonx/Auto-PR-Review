from github import Github
from github import Auth
from dotenv import load_dotenv
import os


load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

GITHUB_ACCESS_TOKEN = os.getenv("GITHUB_ACCESS_TOKEN")


class GitHubClient:
    def __init__(self):
        # Ensure you have GITHUB_TOKEN in your .env file
        token = os.getenv("GITHUB_ACCESS_TOKEN")
        if not token:
            raise ValueError("GITHUB_TOKEN not found in environment variables.")
        self.client = Github(token)

    def get_pull_request_diff(self, repo_name: str, pr_number: int) -> str:
        """
        Fetches the raw diff of a pull request.
        The 'diff' shows exactly what lines were added or removed.
        """
        repo = self.client.get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        
        # We fetch the files changed in the PR
        files = pr.get_files()
        diff_text = ""
        
        for file in files:
            diff_text += f"File: {file.filename}\n"
            diff_text += f"Changes:\n{file.patch}\n"
            diff_text += "-" * 20 + "\n"
            
        return diff_text

    def post_comment(self, repo_name: str, pr_number: int, comment: str):
        """
        Posts the final consolidated AI review as a comment on the PR.
        """
        repo = self.client.get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        pr.create_issue_comment(comment)
        print(f"Successfully posted review to PR #{pr_number}")

    def get_unreviewed_prs(self, repo_name: str, bot_username: str):
        """
        Fetches open PRs that don't have a comment from the bot yet.
        """
        repo = self.client.get_repo(repo_name)
        open_prs = repo.get_pulls(state='open')
        unreviewed = []

        for pr in open_prs:
        # Check if the bot has already commented to avoid infinite loops
            comments = pr.get_issue_comments()
            already_reviewed = any(comment.user.login == bot_username for comment in comments)
        
            if not already_reviewed:
                unreviewed.append(pr)
            
        return unreviewed


if __name__ == "__main__":
    
    TEST_REPO = "spacedragonx/Test-repo"
    TEST_PR = 1
    
    gh = GitHubClient()
    try:
        content = gh.get_pull_request_diff(TEST_REPO, TEST_PR)
        print("Fetched Diff Content:\n", content[:]) 
    except Exception as e:
        print(f"Error: {e}")


