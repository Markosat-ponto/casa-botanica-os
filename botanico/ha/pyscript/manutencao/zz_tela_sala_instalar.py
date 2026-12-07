"""Instala a Tela da Sala do BOTÂNICO (07/12/2026, Claude).

Copia para /config/www/botanico-tela/:
- botanico-tela-card.js e index.html (versão leve, sem login) do repositório, versão fixada por commit;
- mascote-corpo-inteiro.webp (arte oficial do repositório, reserva);
- mascote-corpo-inteiro.png e superficie-botanica.png, copiados do próprio
  app Agente Central pela rede interna do Home Assistant (mesma arte da
  interface nova).
Não apaga nada. Resultado em pyscript.tela_sala.
"""

REPO = "https://raw.githubusercontent.com/Markosat-ponto/casa-botanica-os/376f01f90470ddca04945f915dbf15616576d291/"
AGENTE = "http://local-botanico-agent:8099/assets/botanico/"


@pyscript_compile
def _instalar(repo, agente):
    import os, urllib.request
    destino = "/config/www/botanico-tela"
    os.makedirs(destino, exist_ok=True)
    itens = [
        (repo + "botanico/ha/www/botanico-tela/botanico-tela-card.js", "botanico-tela-card.js"),
        (repo + "botanico/ha/www/botanico-tela/index.html", "index.html"),
        (repo + "botanico/assets/mascote/botanico_corpo_720.webp", "mascote-corpo-inteiro.webp"),
        (agente + "mascote-corpo-inteiro.png", "mascote-corpo-inteiro.png"),
        (agente + "superficie-botanica.png", "superficie-botanica.png"),
    ]
    feitos, falhas = [], []
    for url, nome in itens:
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                dados = r.read()
            if len(dados) < 200:
                raise ValueError("arquivo vazio")
            with open(os.path.join(destino, nome), "wb") as f:
                f.write(dados)
            feitos.append(nome)
        except Exception as e:  # noqa
            falhas.append(nome + ": " + str(e)[:80])
    return feitos, falhas


@time_trigger("startup")
def tela_sala_instalar():
    feitos, falhas = task.executor(_instalar, REPO, AGENTE)
    state.set("pyscript.tela_sala", "ok" if not falhas else "parcial",
              feitos=feitos, falhas=falhas)
