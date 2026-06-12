import argparse
import json
from pathlib import Path


def lines_for(record: dict) -> list[str]:
    title = record.get("title") or record.get("title_guess") or ""
    year = str(record.get("year") or "")[:4]
    journal = record.get("journal") or record.get("期刊") or ""
    doi = record.get("doi") or record.get("DOI") or ""
    keywords = record.get("keywords") or record.get("关键词") or ""
    note = record.get("idea") or record.get("可借鉴idea") or record.get("project_relevance") or record.get("与我项目的关系") or ""
    file_path = record.get("path") or record.get("当前路径") or ""

    out = ["TY  - JOUR"]
    if title:
        out.append(f"TI  - {title}")
    authors = record.get("authors") or record.get("作者") or []
    if isinstance(authors, str):
        authors = [a.strip() for a in authors.replace("；", ";").split(";") if a.strip()]
    for author in authors:
        out.append(f"AU  - {author}")
    if year:
        out.append(f"PY  - {year}")
    if journal:
        out.append(f"JO  - {journal}")
    if doi:
        out.append(f"DO  - {doi}")
    if keywords:
        if isinstance(keywords, str):
            keywords = [k.strip() for k in keywords.replace("；", ";").split(";") if k.strip()]
        for kw in keywords:
            out.append(f"KW  - {kw}")
    if note:
        out.append(f"N1  - {note}")
    if file_path:
        normalized = Path(file_path).absolute().as_posix()
        out.append(f"L1  - file:///{normalized}")
    out.append("ER  -")
    return out


def main():
    parser = argparse.ArgumentParser(description="Write EndNote RIS from confirmed literature records JSON.")
    parser.add_argument("--records", required=True, help="JSON list of literature records.")
    parser.add_argument("--out", required=True, help="RIS output path.")
    args = parser.parse_args()

    records = json.loads(Path(args.records).read_text(encoding="utf-8"))
    parts = []
    for record in records:
        if record.get("skip_ris") or record.get("是否已导入EndNote") == "是":
            continue
        parts.extend(lines_for(record))
        parts.append("")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(parts), encoding="utf-8")
    print(json.dumps({"out": str(out), "records": len([r for r in records if not r.get("skip_ris")])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
