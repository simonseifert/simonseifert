"""Rewrite the "Recently shipped" block in README.md from public GitHub activity."""
import json, os, re, urllib.request

USER = "simonseifert"
LIMIT = 5
START, END = "<!-- recent:start -->", "<!-- recent:end -->"


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


repos = get(f"https://api.github.com/users/{USER}/repos?type=owner&sort=pushed&per_page=30")
repos = [r for r in repos if not r["fork"] and not r["private"] and r["name"] != USER][:LIMIT]

lines = []
for r in repos:
    commits = get(f"https://api.github.com/repos/{USER}/{r['name']}/commits?per_page=1")
    msg = commits[0]["commit"]["message"].splitlines()[0] if commits else ""
    date = r["pushed_at"][:10]
    lines.append(f"- [**{r['name']}**]({r['html_url']}): {msg} ({date})")

with open("README.md", encoding="utf-8") as f:
    readme = f.read()
block = f"{START}\n" + "\n".join(lines) + f"\n{END}"
new = re.sub(re.escape(START) + r".*?" + re.escape(END), block, readme, flags=re.S)
if new != readme:
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(new)
    print("README updated")
else:
    print("no change")
