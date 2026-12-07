#!/usr/bin/env python3
"""Publica no Instagram pela API oficial (Instagram Login), sem dependências externas.

Configuração (variáveis de ambiente, uma dupla por marca):
  IG_ACADEMIA_TOKEN, IG_ACADEMIA_ID
  IG_SOFTWAREHOUSE_TOKEN, IG_SOFTWAREHOUSE_ID

Uso:
  python3 ig_post.py academia --image https://.../foto.jpg --caption "Texto"
  python3 ig_post.py softwarehouse --images https://a.jpg https://b.jpg --caption "Carrossel"
  python3 ig_post.py academia --video https://.../video.mp4 [--cover https://.../capa.jpg] --caption "Reel"
  python3 ig_post.py academia --refresh        # só para tokens do login do Instagram (60 dias)

Observação: a API exige que a mídia esteja em uma URL pública (https).
"""
import argparse, json, os, sys, time
import urllib.parse, urllib.request, urllib.error

# Login unificado (Facebook Login for Business): token de usuário do sistema,
# que não expira. Para tokens do "login do Instagram", defina
# IG_API_BASE=https://graph.instagram.com/v21.0
API = os.environ.get("IG_API_BASE", "https://graph.facebook.com/v21.0")


def call(method, url, params):
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Erro da API ({e.code}): {e.read().decode()}")


def wait_ready(container, token):
    for _ in range(60):
        st = call("GET", f"{API}/{container}", {"fields": "status_code", "access_token": token})
        code = st.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            sys.exit(f"Processamento falhou: {st}")
        time.sleep(5)
    sys.exit("Tempo esgotado esperando a mídia ser processada.")


def create(ig_id, token, **fields):
    res = call("POST", f"{API}/{ig_id}/media", {**fields, "access_token": token})
    wait_ready(res["id"], token)
    return res["id"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("brand", help="academia ou softwarehouse")
    p.add_argument("--image")
    p.add_argument("--images", nargs="+")
    p.add_argument("--video")
    p.add_argument("--cover", help="URL da capa do Reel (opcional)")
    p.add_argument("--caption", default="")
    p.add_argument("--refresh", action="store_true")
    a = p.parse_args()

    key = a.brand.upper().replace("-", "").replace("_", "")
    token = os.environ.get(f"IG_{key}_TOKEN")
    ig_id = os.environ.get(f"IG_{key}_ID")
    if not token or not ig_id:
        sys.exit(f"Defina IG_{key}_TOKEN e IG_{key}_ID no ambiente.")

    if a.refresh:
        if "graph.instagram.com" not in API:
            sys.exit("Token de usuário do sistema não expira; não precisa renovar.")
        res = call("GET", "https://graph.instagram.com/refresh_access_token",
                   {"grant_type": "ig_refresh_token", "access_token": token})
        print("Novo token (guarde no lugar do antigo):", res.get("access_token"))
        return

    if a.images:
        if not 2 <= len(a.images) <= 10:
            sys.exit("Carrossel aceita de 2 a 10 imagens.")
        kids = [create(ig_id, token, image_url=u, is_carousel_item="true") for u in a.images]
        container = create(ig_id, token, media_type="CAROUSEL",
                           children=",".join(kids), caption=a.caption)
    elif a.video:
        extra = {"cover_url": a.cover} if a.cover else {}
        container = create(ig_id, token, media_type="REELS", video_url=a.video,
                           caption=a.caption, share_to_feed="true", **extra)
    elif a.image:
        container = create(ig_id, token, image_url=a.image, caption=a.caption)
    else:
        sys.exit("Informe --image, --images ou --video.")

    res = call("POST", f"{API}/{ig_id}/media_publish",
               {"creation_id": container, "access_token": token})
    print("Publicado. ID da mídia:", res.get("id"))


if __name__ == "__main__":
    main()
