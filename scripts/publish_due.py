#!/usr/bin/env python3
"""Publica no Instagram o próximo post aprovado e vencido da pasta posts/.

Cada post é uma pasta posts/AAAA-MM-DD-slug/ com:
  post.json  -> {"date": "2026-12-02", "status": "approved", "caption": "...", "image": "imagem.jpg"}
                (Reel: troque "image" por "video": "video.mp4"; "cover": "capa.jpg" é opcional)
  imagem.jpg -> JPEG (a API do Instagram só aceita JPEG)
  video.mp4  -> MP4 H.264, vertical 9:16, até 90 s (Reel)

status: draft (não publica) | approved (publica quando a data chegar) | published
Publica no máximo UM post por execução. Com --dry-run só mostra o que faria.
"""
import json, os, subprocess, sys
from datetime import datetime, timedelta, timezone

BRAND = "softwarehouse"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = os.path.join(ROOT, "posts")


def today_brt():
    return (datetime.now(timezone.utc) - timedelta(hours=3)).date().isoformat()


def due_posts(today):
    out = []
    for name in sorted(os.listdir(POSTS)):
        path = os.path.join(POSTS, name, "post.json")
        if not os.path.isfile(path):
            continue
        meta = json.load(open(path, encoding="utf-8"))
        if meta.get("status") == "approved" and meta.get("date", "9999") <= today:
            out.append((name, path, meta))
    return out


def main():
    dry = "--dry-run" in sys.argv
    today = os.environ.get("TODAY_OVERRIDE") or today_brt()
    due = due_posts(today)
    if not due:
        print(f"Nenhum post aprovado e vencido para {today}.")
        return
    name, path, meta = due[0]
    repo = os.environ.get("GITHUB_REPOSITORY", "USUARIO/REPO")
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    base = f"https://raw.githubusercontent.com/{repo}/{branch}/posts/{name}/"
    if meta.get("video"):
        media = ["--video", base + meta["video"]]
        if meta.get("cover"):
            media += ["--cover", base + meta["cover"]]
        print(f"Post escolhido: {name}\nReel: {media[1]}")
    elif meta.get("image"):
        media = ["--image", base + meta["image"]]
        print(f"Post escolhido: {name}\nImagem: {media[1]}")
    else:
        sys.exit(f"{name}: post.json precisa de \"image\" ou \"video\".")
    if dry:
        print("(dry-run) nada foi publicado.")
        return
    cmd = [sys.executable, os.path.join(ROOT, "scripts", "ig_post.py"), BRAND,
           *media, "--caption", meta["caption"]]
    res = subprocess.run(cmd, capture_output=True, text=True)
    print(res.stdout)
    if res.returncode != 0:
        sys.exit(res.stderr or "Falha ao publicar.")
    meta["status"] = "published"
    meta["published_at"] = datetime.now(timezone.utc).isoformat()
    meta["media_result"] = res.stdout.strip()
    json.dump(meta, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
