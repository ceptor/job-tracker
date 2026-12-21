"""PLAN.md -> PLAN.html (stdlib only). Run: python plan_html.py  — re-run after every edit of PLAN.md."""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, OUT = HERE / "PLAN.md", HERE / "PLAN.html"


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])_(.+?)_(?![\w*])", r"<i>\1</i>", s)
    s = re.sub(r"(https?://[^\s<)]+)", r'<a href="\1" target=_blank>\1</a>', s)
    return s


def slug(s, used):
    base = re.sub(r"[^\w]+", "-", s.lower()).strip("-")[:40] or "s"
    k, i = base, 2
    while k in used:
        k, i = f"{base}-{i}", i + 1
    used.add(k)
    return k


def convert(md):
    lines, out, toc, used = md.splitlines(), [], [], set()
    i, in_section = 0, False
    title = "Plan"
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        m = re.match(r"(#{1,3}) (.+)", ln)
        if m:
            lvl, text = len(m.group(1)), m.group(2)
            if lvl == 1:
                title = text
                out.append(f"<h1>{inline(text)}</h1>")
            elif lvl == 2:
                if in_section:
                    out.append("</section>")
                sid = slug(text, used)
                cls = " status" if text.startswith("Статус") else ""
                out.append(f'<section class="card{cls}" id="{sid}"><h2>{inline(text)}</h2>')
                toc.append((2, text, sid))
                in_section = True
            else:
                sid = slug(text, used)
                st = re.match(r"Этап (\d+)\.\s*(.*?)\s*\(([^)]*)\)$", text)
                if st:
                    out.append(f'<h3 class=stage id="{sid}"><span class=snum>{st.group(1)}</span>{inline(st.group(2))}'
                               f'<span class=when>{inline(st.group(3))}</span></h3>')
                else:
                    out.append(f'<h3 id="{sid}">{inline(text)}</h3>')
                toc.append((3, text, sid))
            i += 1
            continue
        if ln.strip() == "---":
            i += 1
            continue
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").rstrip())
                i += 1
            out.append(f"<blockquote>{inline(' '.join(buf))}</blockquote>")
            continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head, body = rows[0], rows[1:]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
                       + "</tbody></table>")
            continue
        lm = re.match(r"(\s*)(-|\d+\.) (.+)", ln)
        if lm:
            tag = "ol" if lm.group(2)[0].isdigit() else "ul"
            items = []
            while i < len(lines):
                m2 = re.match(r"(\s*)(-|\d+\.) (.+)", lines[i])
                if m2 and not m2.group(1):
                    items.append(m2.group(3))
                elif lines[i].startswith("  ") and items and lines[i].strip():
                    items[-1] += " " + lines[i].strip()
                else:
                    break
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#|>|\||\s*- |\s*\d+\. |---)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")
    if in_section:
        out.append("</section>")
    nav = "".join(f'<a class=l{l} href="#{sid}">{inline(re.sub(r" \(.*?\)$", "", t))}</a>' for l, t, sid in toc)
    return title, nav, "\n".join(out)


CSS = """
:root{--bg:#eef0f3;--card:#fbfbfc;--ink:#1f2937;--muted:#6b7280;--line:#e5e7eb;--blue:#0a66c2;--red:#c92a2a}
*{box-sizing:border-box}
body{margin:0;font:15px/1.6 -apple-system,"Segoe UI",system-ui,sans-serif;color:var(--ink);background:var(--bg)}
.wrap{display:grid;grid-template-columns:260px minmax(0,1000px);gap:28px;padding:28px 24px;justify-content:center}
nav{position:sticky;top:20px;align-self:start;max-height:calc(100vh - 40px);overflow:auto;font-size:13.5px}
nav a{display:block;color:var(--muted);text-decoration:none;padding:3px 10px;border-left:2px solid transparent}
nav a:hover{color:var(--ink);border-left-color:var(--red)} nav a.l2{color:var(--ink);font-weight:600;margin-top:8px}
nav a.l3{padding-left:20px}
h1{font-size:26px;margin:0 0 18px} h2{font-size:19px;margin:0 0 12px}
h3{font-size:16px;margin:22px 0 8px}
.card{background:var(--card);border-radius:12px;padding:20px 26px;margin:0 0 18px;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.card.status{border-left:4px solid var(--red)}
h3.stage{display:flex;align-items:center;gap:10px;padding-top:16px;border-top:1px solid var(--line)}
.snum{flex:none;width:30px;height:30px;border-radius:50%;background:var(--blue);color:#fff;display:flex;
  align-items:center;justify-content:center;font-size:14px}
.when{margin-left:auto;font-weight:500;font-size:12.5px;color:var(--muted);background:#eef2f7;border-radius:999px;padding:1px 10px}
blockquote{margin:0 0 18px;background:var(--card);border-left:4px solid var(--blue);border-radius:8px;padding:14px 18px;
  box-shadow:0 1px 3px rgba(0,0,0,.05)}
code{background:#eef2f7;border-radius:4px;padding:1px 5px;font-size:13px}
table{border-collapse:collapse;width:100%;margin:6px 0 10px;font-size:14px}
th{text-align:left;color:var(--muted);font-weight:500;border-bottom:1px solid var(--line);padding:7px 10px}
td{border-bottom:1px solid #f0f1f3;padding:7px 10px;vertical-align:top}
ul,ol{padding-left:22px;margin:6px 0 10px} li{margin:3px 0} a{color:var(--blue)}
@media (max-width:900px){.wrap{grid-template-columns:1fr}nav{display:none}}
@media print{nav{display:none}.wrap{display:block}.card{box-shadow:none;border:1px solid var(--line)}}
"""

if __name__ == "__main__":
    title, nav, body = convert(SRC.read_text(encoding="utf-8"))
    OUT.write_text(f"<!doctype html><meta charset=utf-8><title>{html.escape(title)}</title><style>{CSS}</style>"
                   f"<div class=wrap><nav>{nav}</nav><main>{body}</main></div>", encoding="utf-8")
    print(OUT)
