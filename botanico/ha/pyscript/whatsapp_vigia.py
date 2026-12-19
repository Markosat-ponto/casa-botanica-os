"""Vigia do WhatsApp do Botânico (Casa Botânica, 2026-12-19).

Problema (11 a 15/12/2026): o gateway do WhatsApp continuava "conectado" e recebendo
mensagens, mas o servidor recusava tudo que o Botânico enviava (erro 479). O cartão
dizia "aceito" e ninguém percebeu: acessos de hóspede não chegaram.

O que faz: a cada 10 minutos lê os registros do app WhatsApp Gateway (pela API do
Supervisor, só leitura) e procura envio recusado pelo servidor. Achando erro novo,
dispara o evento botanico_whatsapp_envio_recusado. A automação
"WhatsApp — vigia de envio recusado" avisa o Theo pelo app do Home Assistant (nunca
pelo WhatsApp, que é o que estaria quebrado).

Não envia nada, não mexe no gateway, não guarda texto de mensagem.
Estado de diagnóstico: pyscript.whatsapp_vigia. Serviço manual: pyscript.whatsapp_vigia_conferir.
"""

SLUG = "605cee21_whatsapp"
PADROES = ["smax-invalid", "stanza rejected", "(479)"]
_ultimo = "pyscript.whatsapp_vigia_ultimo_erro"


@pyscript_compile
async def _ler_registros(slug):
    import os
    import aiohttp
    token = os.environ.get("SUPERVISOR_TOKEN")
    if not token:
        return None, "sem_token"
    url = f"http://supervisor/addons/{slug}/logs"
    headers = {"Authorization": f"Bearer {token}", "Accept": "text/plain", "Range": "entries=:-600:"}
    status = "sem_resposta"
    try:
        async with aiohttp.ClientSession() as s:
            for h in (headers, {k: v for k, v in headers.items() if k != "Range"}):
                async with s.get(url, headers=h, timeout=aiohttp.ClientTimeout(total=20)) as r:
                    if r.status == 200:
                        return await r.text(), "ok"
                    status = f"http_{r.status}"
        return None, status
    except Exception as e:
        return None, f"erro_{type(e).__name__}"


@pyscript_compile
def _erros(texto, padroes):
    import json
    achados = []
    for linha in texto.splitlines():
        if not any(p in linha for p in padroes):
            continue
        i = linha.find("{")
        if i < 0:
            continue
        try:
            d = json.loads(linha[i:])
        except Exception:
            continue
        t = d.get("time")
        if isinstance(t, (int, float)):
            achados.append(int(t))
    return achados


state.persist(_ultimo, default_value="0")


@service
def whatsapp_vigia_conferir():
    """Confere agora se o WhatsApp do Botânico teve envio recusado."""
    texto, status = _ler_registros(SLUG)
    if texto is None:
        state.set("pyscript.whatsapp_vigia", "sem_leitura",
                  new_attributes={"friendly_name": "WhatsApp — vigia de envio", "motivo": status})
        log.warning(f"Vigia WhatsApp: não consegui ler os registros ({status})")
        return
    tempos = _erros(texto, PADROES)
    try:
        ultimo = int(float(state.get(_ultimo)))
    except Exception:
        ultimo = 0
    if ultimo == 0:
        # Primeira vez: só marca o ponto de partida, não avisa erro antigo.
        ultimo = max(tempos) if tempos else 1
        state.set(_ultimo, str(ultimo))
    novos = [t for t in tempos if t > ultimo]
    if novos:
        state.set(_ultimo, str(max(novos)))
        event.fire("botanico_whatsapp_envio_recusado", quantidade=len(novos), ultimo_ms=max(novos))
    state.set("pyscript.whatsapp_vigia", "recusando" if novos else "ok",
              new_attributes={"friendly_name": "WhatsApp — vigia de envio",
                              "recusados_agora": len(novos),
                              "recusados_na_janela": len(tempos)})


@time_trigger("startup", "cron(*/10 * * * *)")
def _conferencia_periodica():
    whatsapp_vigia_conferir()
