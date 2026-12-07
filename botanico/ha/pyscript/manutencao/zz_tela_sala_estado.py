"""Tela da Sala, versão leve (07/12/2026, Claude).

Grava /config/www/botanico-tela/estado.json com só o que a tela mostra:
estado do satélite de voz da sala e clima. Nada sensível: o arquivo fica
acessível na rede local sem login, para a TV Box (navegador antigo) ler.
"""

SATELITE = "assist_satellite.tvbox_5g_0117_voice_assistant_satelite_assist"  # Ava na TV Box (07/12)
CLIMA = "weather.forecast_casa"


@pyscript_compile
def _gravar(dados):
    import json, os
    destino = "/config/www/botanico-tela"
    os.makedirs(destino, exist_ok=True)
    tmp = os.path.join(destino, "estado.json.tmp")
    with open(tmp, "w") as f:
        json.dump(dados, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(destino, "estado.json"))


def _publicar():
    sat = state.get(SATELITE) if state.exist(SATELITE) else "unavailable"
    temp = None
    cond = ""
    if state.exist(CLIMA):
        cond = state.get(CLIMA)
        temp = state.getattr(CLIMA).get("temperature")
    task.executor(_gravar, {"satelite": sat, "temperatura": temp, "clima": cond})


@state_trigger(f"{SATELITE}", f"{CLIMA}")
def tela_sala_estado_mudou():
    _publicar()


@time_trigger("startup", "cron(*/10 * * * *)")
def tela_sala_estado_periodico():
    _publicar()
