import html

css_str = """
table {
    border-collapse: collapse;
    width: 100%;
}
th, td {
    border-bottom: 1px solid #ddd;
    padding: 3px;
    text-align: left;
}
"""
html_header_str = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html_title}</title>
<style>{css_str}</style>
</head>
<body>
"""

thead_str = """<tr>
<th style="text-align: center;">Rank</th>
<th style="width: 20%;">Model</th>
{metrics}
<th style="width: 40%;">Paper</th>
<th>Code</th>
<th>Year</th>
</tr>
"""
tbody_str = """<tr>
<td style="text-align: center;">{rank}</td>
<td><a href="{paper_url}">{model_name}</a></td>
{metrics}
<td><a href="{paper_url}">{paper_title}</a></td>
<td>{code_links}</td>
<td>{paper_year}</td>
</tr>
"""


def escape_rows(rows: list[dict]) -> list[dict]:
    for row in rows:
        row["model_name"] = html.escape(row["model_name"])
        row["metrics"] = {k: html.escape(v) if v else None for k, v in row["metrics"].items()}
        row["paper_title"] = html.escape(row["paper_title"])
        row["paper_url"] = html.escape(row["paper_url"])
        row["paper_date"] = html.escape(row["paper_date"]) if row["paper_date"] else None
        for code_link in row["code_links"]:
            code_link["title"] = html.escape(code_link["title"])
            code_link["url"] = html.escape(code_link["url"])

    return rows


def make_leaderboard_html(sota: dict, task_name: str = "", dataset_name: str = "", pwc_url: str = "") -> str:
    dataset_metrics = sota["metrics"]
    rows = sota["rows"]
    rows = escape_rows(rows)
    wayback_url = f"https://web.archive.org/web/{pwc_url}"

    # these metrics are included in ImageNet/COCO/SQuAD/WMT2014
    # currently, we ignore them because they are invisible by default
    for metric in ["Hardware Burden", "Operations per network pass"]:
        if metric in dataset_metrics:
            dataset_metrics.remove(metric)

    html_title = f"{dataset_name} Benchmark ({task_name}) | Papers with Code backup"
    h1_str = f"{task_name} on {dataset_name}"
    html = html_header_str.format(html_title=html_title, css_str=css_str)
    html += f"\n<h1>{h1_str}</h1>\n"
    html += (
        f'<p><a href="{wayback_url}" style="margin-right: 30px;">Wayback Machine</a>'
        f'<a href="{pwc_url}" style="margin-right: 30px;">Original URL</a>'
        'Data by <a href="https://web.archive.org/web/20250616051252/https://paperswithcode.com/about">Papers with Code</a>'
        ' (<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC-BY-SA</a>)</p>\n'
    )

    thead_metrics_str = "".join(f"<th>{metric}</th>" for metric in dataset_metrics)
    html += "\n<table>\n"
    html += f"<thead>{thead_str.format(metrics=thead_metrics_str)}</thead>\n"
    html += "<tbody>\n"

    for row_idx, row in enumerate(rows):
        rank = row_idx + 1  # TODO
        model_name = row["model_name"]
        model_metrics = row["metrics"]
        paper_title = row["paper_title"]
        paper_url = row["paper_url"]
        paper_date = row["paper_date"]
        paper_year = paper_date.split("-")[0] if paper_date else ""
        code_links = row["code_links"]
        code_links_str = "<br>\n".join(f'<a href="{link["url"]}">{link["title"]}</a>' for link in code_links)
        if len(code_links) >= 1:
            code_links_str = f"<details><summary>{len(code_links)}</summary>{code_links_str}</details>"

        tbody_metrics_str = "".join(f"<td>{model_metrics.get(metric, '')}</td>" for metric in dataset_metrics)
        html += tbody_str.format(
            rank=rank,
            model_name=model_name,
            metrics=tbody_metrics_str,
            paper_title=paper_title,
            paper_url=paper_url,
            paper_year=paper_year,
            code_links=code_links_str,
        )

    html += "</tbody>\n"
    html += "</table>\n\n"
    html += "</body></html>\n"

    return html
