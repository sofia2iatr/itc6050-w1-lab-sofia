import dlt
import requests


@dlt.resource(write_disposition="replace")
def github_issues(repo: str = "apache/superset"):
    """Yield recent GitHub issues for a public repo."""

    url = f"https://api.github.com/repos/{repo}/issues"
    params = {"state": "all", "per_page": 100, "page": 1}

    while True:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        page = response.json()

        if not page:
            break

        # GitHub mixes pull requests into issues → φιλτράρουμε τα PRs
        for item in page:
            if "pull_request" not in item:
                yield item

        params["page"] += 1

        # cap για το lab (max 500 issues)
        if params["page"] > 5:
            break


if __name__ == "__main__":

    pipeline = dlt.pipeline(
        pipeline_name="github_lab",
        destination="postgres",
        dataset_name="raw",
    )

    info = pipeline.run(github_issues())
    print(info)