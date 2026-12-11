"""Deixa o instalador do Ava Pro na rede da casa (07/12/2026, Claude).

Baixa o APK oficial do GitHub (knoop7/Ava-Pro 0.7.8) para /config/www/ava.apk,
confere o SHA-256 publicado e, se bater, deixa disponível em /local/ava.apk
para a TV Box instalar sem digitar endereço longo. Resultado em pyscript.ava_apk.
"""

URL = "https://github.com/knoop7/Ava-Pro/releases/download/0.7.8/Ava-0.7.8-release.apk"
SHA = "875719a053110d83fdd55b7ffb39e3a98cab7578e4dbd5101db39bffb7055a64"


@pyscript_compile
def _baixar(url, sha):
    import hashlib, os, urllib.request
    destino = "/config/www/ava.apk"
    with urllib.request.urlopen(url, timeout=120) as r:
        dados = r.read()
    calc = hashlib.sha256(dados).hexdigest()
    if calc != sha:
        return "hash_diferente", len(dados)
    tmp = destino + ".tmp"
    with open(tmp, "wb") as f:
        f.write(dados)
    os.replace(tmp, destino)
    return "ok", len(dados)


@time_trigger("startup")
def ava_apk_baixar():
    try:
        st, tam = task.executor(_baixar, URL, SHA)
    except Exception as e:  # noqa
        st, tam = "erro: " + str(e)[:80], 0
    state.set("pyscript.ava_apk", st, bytes=tam)
