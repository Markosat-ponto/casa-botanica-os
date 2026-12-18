"""Corrige a classificação dos e-mails do Airbnb (09/12/2026, Claude).

Problema: o e-mail "Lembrete de reserva: <hóspede> chega em breve!" virava
"reserva cancelada", porque o filtro procurava "cancelad" no corpo inteiro e
o rodapé do Airbnb fala de "noites canceladas" (política de cancelamento).

Correção em /config/packages/airbnb_reservas.yaml:
- cancelamento só quando o ASSUNTO diz cancelada/cancelled;
- novo tipo "lembrete" (assunto com "lembrete"/"chega em breve"), que avisa
  "Airbnb — lembrete de chegada" e não liga alerta de nova reserva nem voz.
Faz backup antes em /config/backups_botanico/. Idempotente.
Resultado em pyscript.airbnb_lembrete_fix.
"""

ARQ = "/config/packages/airbnb_reservas.yaml"
BACKUP = "/config/backups_botanico/airbnb_reservas.yaml.20261209.bak"

VELHO_1 = (
    "        {% if tem_reserva and ('cancelad' in assunto or 'cancelled' in assunto"
    " or 'canceled' in assunto or 'cancelad' in corpo_lower) %}\n"
    "          cancelamento\n"
)
NOVO_1 = (
    "        {% if 'lembrete' in assunto or 'chega em breve' in assunto or 'reminder' in assunto %}\n"
    "          lembrete\n"
    "        {% elif tem_reserva and ('cancelad' in assunto or 'cancelled' in assunto"
    " or 'canceled' in assunto) %}\n"
    "          cancelamento\n"
)

VELHO_2 = "          - conditions: \"{{ tipo_evento == 'cancelamento' }}\"\n"
NOVO_2 = (
    "          - conditions: \"{{ tipo_evento == 'lembrete' }}\"\n"
    "            sequence:\n"
    "              - action: input_text.set_value\n"
    "                target:\n"
    "                  entity_id: input_text.airbnb_ultimo_evento\n"
    "                data:\n"
    "                  value: \"{{ ('Lembrete: ' ~ trigger.event.data.get('subject', '')) | truncate(255, true, '') }}\"\n"
    "              - action: script.airbnb_notificar_celulares\n"
    "                data:\n"
    "                  titulo: Airbnb — lembrete de chegada\n"
    "                  mensagem: \"{{ trigger.event.data.get('subject', 'Confira os detalhes no Airbnb.') }}\"\n"
    "                  tag: \"{{ chave | truncate(120, true, '') }}\"\n"
    + VELHO_2
)


@pyscript_compile
def _corrigir():
    import os
    with open(ARQ, encoding="utf-8") as f:
        texto = f.read()
    if "tipo_evento == 'lembrete'" in texto:
        return "ja_corrigido"
    if texto.count(VELHO_1) != 1 or texto.count(VELHO_2) != 1:
        return "trecho_nao_encontrado"
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        with open(BACKUP, "w", encoding="utf-8") as f:
            f.write(texto)
    novo = texto.replace(VELHO_1, NOVO_1).replace(VELHO_2, NOVO_2)
    with open(ARQ, "w", encoding="utf-8") as f:
        f.write(novo)
    return "corrigido"


@time_trigger("startup")
def airbnb_lembrete_fix():
    resultado = task.executor(_corrigir)
    state.set("pyscript.airbnb_lembrete_fix", resultado)
