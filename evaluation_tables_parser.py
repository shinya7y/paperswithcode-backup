import gzip
import json

from leaderboard_html import make_leaderboard_html


def print_sota(sota: dict) -> None:
    # metrics = sota["metrics"]
    rows = sota["rows"]
    for row in rows:
        print(row)


def main(max_tasks: int | None = None, max_datasets: int | None = None) -> None:
    json_gz_path = "data/20250725220535/evaluation-tables.json.gz"
    with gzip.open(json_gz_path, mode="rb") as fp:
        tasks = json.loads(fp.read().decode())

    print(f"found {len(tasks)} tasks.")
    if max_tasks is not None:
        tasks = tasks[:max_tasks]

    for task in tasks:
        task_name = task["task"]
        datasets = task["datasets"]
        if max_datasets is not None:
            datasets = datasets[:max_datasets]

        for dataset in datasets:
            dataset_links = dataset["dataset_links"]
            if not dataset_links[0]["url"].startswith("https://paperswithcode.com/sota/"):
                raise ValueError(f"Unexpected dataset_links: {dataset_links}")
            pwc_url = dataset_links[0]["url"]
            html_path = dataset_links[0]["url"].replace("https://paperswithcode.com/sota/", "docs/sota/") + ".html"

            dataset_name = dataset["dataset"]
            sota = dataset["sota"]
            # print_sota(sota)
            html = make_leaderboard_html(sota, task_name=task_name, dataset_name=dataset_name, pwc_url=pwc_url)
            with open(html_path, "w") as f:
                f.write(html)


if __name__ == "__main__":
    main()
    # main(max_tasks=1, max_datasets=1)  # for debug
