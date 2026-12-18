"""Instala os emblemas das abas (06/12/2026, Claude): extrai emblemas.zip
(baixado pelo Downloader na pasta do pyscript) para /config/www/casa-botanica/emblemas/.
Não apaga nada; só cria/atualiza os .webp."""

@pyscript_compile
def _instalar():
    import os, zipfile
    origem = "/config/pyscript/emblemas.zip"
    destino = "/config/www/casa-botanica/emblemas"
    if not os.path.exists(origem):
        return "sem_zip", 0
    os.makedirs(destino, exist_ok=True)
    n = 0
    with zipfile.ZipFile(origem) as z:
        for nome in z.namelist():
            if "/" in nome or not nome.endswith(".webp"):
                continue
            with open(os.path.join(destino, nome), "wb") as f:
                f.write(z.read(nome))
            n += 1
    return "ok", n

@time_trigger("startup")
def emblemas_instalar():
    st, n = task.executor(_instalar)
    state.set("pyscript.emblemas", st, arquivos=n)
