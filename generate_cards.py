"""Generate profile SVG cards from public GitHub repository data."""
import argparse
from collections import Counter
from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

USER = "JoanAquinoVasquez"
OUTPUT = Path(__file__).resolve().parent


def card(title, body, height=200):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="{height}" viewBox="0 0 440 {height}" role="img">
  <title>{escape(title)}</title>
  <rect x="1" y="1" width="438" height="{height-2}" rx="12" fill="#1a1b26" stroke="#414868"/>
  <g font-family="Segoe UI, Arial, sans-serif">
    <text x="22" y="34" fill="#7aa2f7" font-size="19" font-weight="700">{escape(title)}</text>
    {body}
  </g>
</svg>
'''


def row(y, label, value):
    return (f'<text x="22" y="{y}" fill="#c0caf5" font-size="15">{escape(label)}</text>'
            f'<text x="416" y="{y}" text-anchor="end" fill="#9ece6a" font-size="16" font-weight="700">{escape(str(value))}</text>')


def fetch_repos():
    repos = []
    page = 1
    while True:
        headers = {"User-Agent": "profile-cards", "Accept": "application/vnd.github+json"}
        if token := os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = f"Bearer {token}"
        request = Request(
            f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}",
            headers=headers,
        )
        with urlopen(request, timeout=30) as response:
            batch = json.load(response)
        repos.extend(batch)
        if len(batch) < 100:
            return [repo for repo in repos if not repo["fork"]]
        page += 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="Use CV information for the initial cards")
    args = parser.parse_args()
    if args.preview:
        stats = card("Perfil profesional", row(70, "Experiencia en software", "3+ años")
                     + row(108, "Proyectos destacados", "4")
                     + row(146, "Certificaciones Claude", "3"))
        tech = card("Áreas de trabajo", row(70, "Desarrollo", "Laravel · React")
                    + row(108, "QA Automation", "Java · Selenium")
                    + row(146, "IA generativa", "RAG · Gemini"))
    else:
        repos = fetch_repos()
        stats = card("GitHub · Repositorios públicos", row(70, "Repositorios propios", len(repos))
                     + row(108, "Estrellas recibidas", sum(repo["stargazers_count"] for repo in repos))
                     + row(146, "Lenguajes registrados", len({repo["language"] for repo in repos if repo["language"]})))
        counts = Counter(repo["language"] for repo in repos if repo["language"])
        top = counts.most_common(5)
        if top:
            body = ""
            for index, (language, count) in enumerate(top):
                y = 60 + index * 27
                width = round(190 * count / top[0][1])
                body += (f'<text x="22" y="{y+12}" fill="#c0caf5" font-size="13">{escape(language)}</text>'
                         f'<rect x="160" y="{y}" width="{width}" height="14" rx="5" fill="#7aa2f7"/>'
                         f'<text x="416" y="{y+12}" text-anchor="end" fill="#c0caf5" font-size="13">{count}</text>')
            tech = card("Lenguajes por repositorio", body, 205)
        else:
            tech = card("Lenguajes por repositorio", row(70, "Sin lenguajes registrados", ""))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "github-stats.svg").write_text(stats, encoding="utf-8")
    (OUTPUT / "languages.svg").write_text(tech, encoding="utf-8")


if __name__ == "__main__":
    main()
