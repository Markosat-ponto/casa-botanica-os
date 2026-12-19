# Changelog — Botânico

## 2026-12-19 — Vigia do WhatsApp

- Novo `botanico/ha/pyscript/whatsapp_vigia.py`: a cada 10 min lê os registros do WhatsApp Gateway
  (só leitura) e, se aparecer envio recusado (erro 479), dispara `botanico_whatsapp_envio_recusado`.
- `whatsapp_vigia_automacao.yaml`: avisa o Theo pelo app do HA no iPhone e no Realme, mais aviso no
  painel. Nunca pelo WhatsApp. No máximo 1 aviso a cada 30 min. Na primeira leitura não avisa erro antigo.
- Instalado no HA: pyscript recarregado e automação `automation.whatsapp_vigia_de_envio_recusado` criada.
  Teste silencioso: leu os registros do gateway, estado `ok`, 0 recusas. O aviso no celular ainda não
  foi disparado de verdade (só dispara se houver recusa).

## 2026-12-18 — WhatsApp voltou a enviar

- De 11/12 a 15/12, todo envio pelo gateway do WhatsApp era recusado pelo servidor (erro 479,
  sessão de aparelho desatualizada).
- O último erro foi em 15/12 às 02:57. Nesse período o gateway se atualizou sozinho até a versão 2.3.1.
- Nos registros de 15/12 a 18/12 não há nenhum 479 nem mensagem recusada. Saíram acesso de hóspede,
  avisos do Vigia, "Chegando em casa" e respostas ao Theo.
- Não foi preciso apagar a sessão nem ler QR code de novo.
- Fica pendente: o portal ainda mostra "aceito pelo WhatsApp" mesmo quando o servidor recusa depois.
  O WhatsApp não avisa o Home Assistant dessa recusa.

## 2026-12-13 — Boas-vindas automáticas na TV do Oliva, botão de TV no cartão e calendário novo

- Nova automação "Oliva: boas-vindas automáticas na TV". Quando o acesso do Oliva é gerado no cartão
  (evento `botanico_acesso_hospede`), ela agenda a boas-vindas para as 14h do dia do check-in
  (`input_datetime.oliva_boas_vindas_na_tv`) e liga `input_boolean.oliva_boas_vindas_pendente`.
  - Às 14h, liga a TV e mostra a mensagem pelo `script.hospede_mostrar_mensagem_na_tv`. Fica até 1 h, sem som.
  - Se o hóspede abrir o portão pelo link no dia do check-in ou no seguinte, a mensagem aparece de novo, uma vez só.
  - Nome na mensagem: ao gerar o acesso, o cartão guarda o primeiro nome digitado em
    `input_text.oliva_nome_digitado_no_cartao`. A automação copia esse nome para
    `input_text.oliva_nome_nas_boas_vindas`, mas só se ele foi digitado nos últimos 15 min. Assim fica
    "Bem-vindo(a) ao Quarto Oliva, <Nome>! 🌿 …". Sem nome, fica a mensagem geral.
  - Desligar a automação desliga tudo.
- Cartão do Oliva: ícone de TV no topo abre a caixa "Mensagem na TV do quarto", que pede confirmação antes de mostrar.
- A seção "MENSAGEM NA TV DO QUARTO" saiu da aba HÓSPEDE.
- O simulador de hóspede foi para a subpágina `/casa-botanica/simulador`. Na aba HÓSPEDE ficou um botão que leva até ele.
- O calendário padrão do HA foi trocado pelo cartão `custom:casa-botanica-reservas` (mesmo módulo), no estilo da casa:
  - mês com barras do Oliva (verde) e do Terracota (laranja), com meia barra nos dias de entrada e saída;
  - um toque num dia mostra quem está nele;
  - sem toque, mostra as próximas 4 reservas.
- Backup do painel antes da mudança: guardado fora do repositório (painel tinha hash 06fb64e5848943f2).

## 2026-12-13 — Cartões de acesso: conferência de quarto e preenchimento pela reserva

- Motivo: o acesso de um hóspede do Terracota foi gerado no cartão do Oliva e encerrou o hóspede que
  estava no Oliva.
- Novo recurso do painel (módulo inline, fonte em `botanico/ha/www/casa-botanica-hospedes/reserva-guarda.js`).
  Não mexe nos cartões nem nos pyscripts dos portais.
- Cada cartão (Oliva/Terracota) ganha "Reservas do <quarto> (Airbnb)": lista as próximas reservas do
  calendário iCal do próprio quarto. Um toque preenche entrada 14:00, saída 11:00 e o nome, e mostra o final
  do telefone. O telefone continua sendo digitado, porque o Airbnb só informa os 4 últimos dígitos.
- Antes de gerar o acesso:
  - **bloqueia** quando o telefone (4 últimos dígitos) ou o nome é de uma reserva do outro quarto;
  - **pede confirmação** quando não há reserva neste quarto nas datas (reserva direta passa) ou quando o
    telefone não bate com a reserva.
- Nomes: a automação `Airbnb — detalhes completos…` passa a gravar nome+código+quarto em
  `calendar.reservas_casa_botanica` quando chega "reserva confirmada". Reservas anteriores a hoje aparecem
  como "nome ainda não registrado", mas a conferência pelo telefone vale para elas.
- Reservas em botões pequenos numa linha (data ou "Hoje" + primeiro nome, no máximo 3).
- Arrumação dos cartões (mesmo módulo, sem mexer nos arquivos originais): texto do topo encurtado;
  resultado logo abaixo do formulário; "Lembrete de checkout" (com o resumo no título), "Atividade",
  "Mensagem para Airbnb" e "Encerrar acesso do quarto" recolhidos no fim. O botão Encerrar saiu de perto
  dos botões de gerar.
- Para desligar: remover o recurso do painel; tirar o passo "Guardar nome do hóspede…" da automação.

## 2026-12-13 — Mensagem na TV do Oliva: barra do navegador

- `script.hospede_mostrar_mensagem_na_tv`: as setas para baixo, que escondem a barra com o endereço, agora
  são apertadas uma a uma com pausa (4×), repetidas após 15 s e de novo ao reabrir depois do protetor de tela.
  Backup: `script.hospede_mostrar_mensagem_na_tv_backup_2026_12_13`. Ainda falta confirmar na TV.

## 2026-12-10 — Airbnb: consulta (pergunta) não é mais tratada como reserva

- `Airbnb — detalhes completos no WhatsApp…`: e-mail "X enviou uma consulta" virava "PEDIDO DE RESERVA —
  PRECISA DA SUA APROVAÇÃO", com datas "bloqueadas" e lembrete a cada 15 min de "nova reserva".
- Agora há dois tipos: `consulta` (pergunta; aviso "PERGUNTA no Airbnb — ainda NÃO é reserva" com nome,
  datas, a pergunta, valor e link; sem lembrete repetido) e `pedido` (pedido de reserva; aviso de aprovação
  com lembrete, como antes).
- `Airbnb — avisar Theo pelo WhatsApp`: lembrete repetido diz "aviso do Airbnb ainda sem resposta" em vez
  de "você viu a nova reserva". Lembrete pendente da consulta desligado.

## 2026-12-09 — Airbnb: lembrete de chegada não vira mais "reserva cancelada"

- Causa: `Airbnb — processar eventos IMAP` marcava cancelamento se o corpo tivesse "cancelad"; o rodapé
  dos e-mails do Airbnb fala de "noites canceladas" (política de cancelamento).
- Correção (pyscript `zz_airbnb_lembrete_fix`, backup em `/config/backups_botanico/`): cancelamento só pelo
  assunto; novo tipo `lembrete` (assunto com "lembrete"/"chega em breve") que avisa os celulares como
  "Airbnb — lembrete de chegada", sem alerta de nova reserva e sem voz.

## 2026-12-07 — Voz pela TV Box da sala (Ava Pro)

- App Ava Pro (knoop7, 0.7.8) instalado na TV Box com microfone USB; adicionado ao Home Assistant pela integração ESPHome.
- Assistente: "BOTANICO — legado protegido"; palavra de ativação "Hey Jarvis".
- `zz_tela_sala_estado.py` passa a seguir esse satélite: o mascote da tela reage à voz.
- `zz_ava_apk.py` deixa o instalador (SHA-256 conferido) em `/local/ava.apk`.

## 2026-12-07 — TV Box da sala administrada pelo Home Assistant (ADB)

- Integração Android Debug Bridge adicionada (comandos via `androidtv.adb_command`).
- Fully Kiosk definido como tela inicial: abre sozinho quando a TV Box liga.
- Desativados com `pm disable-user` (reversível): `com.google.android.katniss`, `com.adups.fota`,
  `com.cghs.stresstest`, `com.simple.appstore.flymarket`.

## 2026-12-07 — Tela da Sala, versão leve (TV Box antiga)

- A TV Box (Android 7.1.2, WebView Chrome 55) não roda o painel atual do Home Assistant ("navegador não suportado").
- Versão leve em `/local/botanico-tela/index.html`: mesma arte e animações, horizontal e vertical, sem login e sem nenhum controle da casa.
- `zz_tela_sala_estado.py` grava `/config/www/botanico-tela/estado.json` com só o estado do satélite de voz e o clima (nada sensível); a página lê esse arquivo a cada segundo.
- Com isso a TV Box não precisa de usuário do Home Assistant.
- A página calcula a hora de Brasília (UTC-3) sozinha, sem depender do fuso da TV Box (que estava em Portugal e mostrava 3h a mais).

## 2026-12-07 — Tela da Sala (TV Box com Fully Kiosk)

- Dashboard `tela-botanico` (view `sala`, tipo panel, fora da barra lateral, não exige admin) com o cartão `custom:botanico-tela-card`.
- Funciona na horizontal e na vertical (o layout troca sozinho pela orientação da tela).
- Cartão só de exibição: mascote de corpo inteiro (mesmas cores e animações do Agente Central) reagindo ao satélite de voz da sala (ouvindo / pensando / falando / voz desconectada), relógio, data e clima. Sem botões. Escurece das 23h às 6h e se desloca alguns pixels para não marcar a tela.
- Arquivos em `/config/www/botanico-tela/` instalados por `zz_tela_sala_instalar.py` (estado `pyscript.tela_sala`). A arte do Agente Central não pode ser copiada pela rede interna (403), então a tela usa a arte oficial do repositório.
- A interface do Agente Central (ingress) exige usuário admin; por isso ela não é usada na TV Box.
- Acesso previsto: usuário próprio, sem admin ("Tela Sala"), criado pelo Theo; Fully Kiosk com modo quiosque e PIN.
- Reversão: apagar o dashboard `tela-botanico` e o recurso `/local/botanico-tela/botanico-tela-card.js`.

## 2026-12-06 — Satélite de voz da sala: correção de queda em loop

- Sintoma: Botânico de voz "enrolado", respondendo outra coisa; varanda ligou/desligou/ligou (20:13–20:14).
- Causa: app Assist Satellite (v1.1.18, atualizado automaticamente) caía a cada ~4 s — a API de periféricos não conseguia abrir sua porta interna (já em uso). O áudio era cortado no meio das frases e o agente recebia pedaços de fala.
- Correção: `disable_peripheral_api: true` (não usamos botão/LED externo) e `auto_update: false` no app; reinício do app. Satélite conectado e estável.
- Reversão: voltar `disable_peripheral_api` para `false` e `auto_update` para `true` na aba Configuração do app.
- Observação: o desligamento da varanda às 20:58 não veio do Botânico (sem contexto de usuário).

## 2026-12-06 — hóspede sem resposta no WhatsApp e acesso cortado na saída

- Caso real: o acesso do portal acabou no check-out e o hóspede escreveu no
  WhatsApp; o Botânico ficou calado porque o número não estava cadastrado.
- Botânico: número não cadastrado que escreve **enquanto há hóspede na
  casa** (estadia ou janela de saída) recebe um pedido do código da reserva
  ou do código de acesso (sem revelar nada) e o Theo é avisado na hora. No
  máximo uma vez a cada 6 h por número. Fora de estadia, continua em
  silêncio. Os 4 últimos dígitos do telefone da reserva (calendário) servem
  só como indício no aviso ao Theo.
- Aviso urgente ao Theo quando o portal expira ou encerra o acesso de um
  quarto (automação nova no HA).
- Portal do hóspede (Oliva e Terracota), corrigido pelo Claude direto no HA
  (backup dos 4 arquivos em /config/botanico/backup_portal_20261206):
  - causa do corte antes das 11h: a sessão do hóspede expirava 12 h depois
    do login (ex.: entrou 22h50 → perdia o acesso 10h50). Agora a sessão
    vale até o fim da estadia e da janela de ajuda;
  - modo saída: depois do fim do acesso, o hóspede continua logado e vê
    "Abrir portão para sair" (1 vez) e depois "Fechar portão" (1 vez);
  - prorrogar saída sem trocar senha nem derrubar sessão: serviço
    pyscript.<quarto>_portal_prorrogar_saida e cartão "Prorrogar saída do
    hóspede" na aba HÓSPEDE do painel Casa Botânica.
  - Visual aprovado pelo Theo: bloco "Saída" logo abaixo do Botânico, aviso
    piscando (backup em /config/botanico/backup_portal_20261206b).
  - Ainda não testado com hóspede/portão reais; registro de tentativas
    recusadas fica para depois.

## 2026-11-28 — portão: diagnóstico e avisos falsos

- Vigia + IA (aprovado pelo Theo; OpenAI, pago por uso): a cada aviso a IA
  olha a foto e diz ABERTO / FECHADO / NÃO VISÍVEL. Só opina: o 1º aviso
  sempre sai; se ela vir FECHADO, não repete. O aviso também traz a
  descrição feita na abertura, quando for do mesmo episódio.
- Card "IA DA CÂMERA" na Central de Comando (Segurança): análises do mês e
  custo estimado (valor por análise ajustável; saldo real só no site da
  OpenAI). Contador zera todo dia 1.
- Câmera da entrada reconectada pelo ONVIF (mudou de endereço na rede);
  aviso novo se ela ficar 30 min desconectada. Sensor de movimento ainda
  a testar (parece travado em "detectado").

- Correção: desligar `portao_sensor_magnetico_confiavel` também bloqueou o
  aviso principal de abertura (abertura real às 04:46 sem aviso). Religado.
- Novo **Vigia do portão** (no lugar do lembrete antigo, backup no HA):
  portão aberto sem fechar → aviso com 5 min à noite (22h–7h) e 15 min de
  dia; push com foto + WhatsApp em texto; botão "Estou vendo / deixa aberto";
  até 3 avisos; confirma quando fecha. Não aciona o portão.

- Aviso "Portão aberto" com foto: vinha do sensor do pé do portão (lendo
  "aberto" com o portão fechado), não de análise da câmera. Desligado
  `input_boolean.portao_sensor_magnetico_confiavel` até o sensor ser fixado.
- Diagnóstico: o módulo Tuya é de pulso (igual ao controle: abre, para,
  fecha). "Fechar" logo após "abrir" pelo HA não gera pulso; correção dos
  scripts depende de teste físico com o Theo.
- Validador de código do Terracota confirmado no ar (`{"valido": false}` para
  código errado). Tarefa 039 (botão fechar do portal + chat do Botânico no
  portal) enviada ao Codex.

## 2026-11-28 — avisos do Airbnb mais claros

- Automação "Airbnb — detalhes completos no WhatsApp" (backup no HA):
  - mensagem de hóspede não marca mais "reserva pendente" (era a causa dos
    lembretes "Reserva ainda pendente" depois de cada mensagem);
  - pedido de reserva destacado como "PRECISA DA SUA APROVAÇÃO", com
    datas, noites, valor a receber e código;
  - "ÚLTIMA HORA — check-in HOJE/AMANHÃ" quando for o caso;
  - quarto em destaque na 1ª linha (🟢 Oliva / 🟠 Terracota), detectado
    pelo anúncio, pelo assunto ou pelo corpo do e-mail.
- Testado com modelos de texto; ainda não com um e-mail real de pedido de
  reserva (formato do assunto a confirmar no próximo pedido).
- Causa de os avisos virem só com o nome do hóspede: a integração IMAP
  cortava o e-mail em 2.048 caracteres (o do Airbnb tem muito espaço em
  branco). Limite elevado para 30.000 (opção da integração, reversível).
  Código da reserva também passa a ser lido do link `details/HM...`.
- Mensagem de hóspede sai limpa: quem escreveu, período e o texto, sem o
  restante do e-mail (links genéricos, `%opentrack%`, avisos do Airbnb).
  Único link mantido: o de "Responder", que abre direto a conversa no app
  (também no aviso de pedido de reserva). Pedido do Theo; testado com texto
  de exemplo, falta conferir no próximo e-mail real.

## 2026-11-28 — lembrete de reserva repetindo

- Causa: a confirmação "vi" do Theo só valia em mensagens de até 4 palavras;
  "Vi e já vou responder ele lá pelo chat do Airbnb" foi para a IA e a
  reserva ficou pendente, repetindo o lembrete a cada 15 min. A mensagem do
  hóspede (e-mail "RE:") não foi confundida com reserva nova.
- Correção na automação de comandos do WhatsApp (backup no HA): "vi",
  "visto", "ciente", "resolvi" nas 3 primeiras palavras também valem em
  frases longas; testado com 9 frases (inclusive as que não devem valer).
- Lembrete por voz de reserva pendente: confirmado desligado.

## 2026-11-28 — coanfitrião 24 h

- O Botânico não é "turno da noite": atende a qualquer hora. Quando o Theo
  está atendendo, recua; quando o Theo não responde, assume.
- Mensagem comum de hóspede no WhatsApp: aviso ao Theo com botão "Deixa
  comigo"; sem resposta em 4 min, o Botânico responde. Urgências (emergência,
  saída/portão, confirmações, códigos) e canais do quarto: na hora.
- Comandos do Theo no WhatsApp ("Mensagem para você mesmo"): "deixa comigo"
  (silêncio por 2 h) e "Botânico, assume". Interceptados no início da
  automação de comandos (backup no HA).
- Se o gateway informar mensagens enviadas pelo Theo a um hóspede, o
  Botânico recua por 2 h com aquele contato (automação nova).
- Resumo diário passou a cobrir 24 h ("o que resolvi sem você"). 44 testes.

## 2026-11-28 — vários quartos e relatório da manhã

- Botânico v2 atende Oliva e Terracota: um cadastro por quarto (calendário
  de cada um), validação de código no portal do quarto certo
  (`pyscript.<quarto>_validar_codigo`) e eventos de acesso por quarto.
- Relatório da manhã (07:37): resumo da noite no celular do Theo, só quando
  houve algo; ignora testes e mensagens de quem não é hóspede.
- Conferido no HA: `pyscript.oliva_validar_codigo` (Codex, tarefa 036) no
  ar e respondendo `{"valido": false}` para código errado. 40 testes.

## 2026-11-27 — integração com o portal do hóspede (botanico-ui)

- O portal novo (pyscript no HA, login próprio do hóspede) passa a ser a
  fonte de acessos; o painel antigo do HA não é mais usado.
- O Theo desativou o usuário antigo do hóspede no HA (Configurações →
  Pessoas → Usuários; reversível pelo mesmo botão "Ativo").
- Botânico v2: canal `portal` (sessão logada = verificado), escuta o evento
  `botanico_acesso_hospede` (gerado/encerrado/expirado, sem segredos) e
  valida códigos de acesso perguntando ao serviço
  `pyscript.oliva_validar_codigo` (resposta só válido/inválido). Sem o
  serviço, todo código é inválido. 38 testes aprovados.
- Lado do portal (evento, serviço, modo ajuda após encerrar, envio seguro
  de credenciais): tarefa 036 do canal, com o Codex.
- Reload do Botânico passa a ser só do arquivo dele
  (`pyscript.reload` com `global_ctx: file.botanico_v2`), para não
  recarregar o portal do hóspede junto.

## 2026-11-27 — identidade: telefone não prova quem é o hóspede

- O telefone cadastrado numa reserva pode ser de outra pessoa.
- Pedidos sensíveis fora do painel (saída/portão, horário de saída,
  extensão) agora exigem o código da reserva do Airbnb ou o código de
  acesso. Perguntas gerais não exigem.
- Número fora do cadastro que envia um código de reserva válido passa a ser
  reconhecido naquela estadia; sem código, não recebe resposta.
- Cadastro da reserva vem do calendário (datas + código em hash).
- Códigos de reserva mascarados nos registros. 35 testes aprovados.

## 2026-11-27 — canais: painel em modo suporte + WhatsApp (aprovado pelo Theo)

- `input_boolean.hospede_modo_suporte_pos_check_out` (novo).
- `script.hospede_encerrar_acesso`: deixou de trocar a senha e derrubar
  sessões; agora liga o modo suporte. Backup de edição no HA.
- `script.hospede_encerrar_suporte` (novo): desliga modo suporte, troca senha
  do visitante, derruba sessões. Automação "Hóspede — encerrar modo suporte
  (18h ou 5 h após o check-out)"; acesso de novo hóspede só desliga o modo.
- Painel do hóspede: no modo suporte aparecem só o aviso "Precisa de ajuda?"
  e o chat. Mensagens do chat no modo suporte vão para o Botânico v2
  (automação do painel alterada; backup no HA).
- WhatsApp: automação "Botânico v2 — WhatsApp de hóspede para o Botânico".
  Responde em texto, do número do Theo, só para o telefone da reserva
  atual/janela de saída. Ignora o Theo, grupos, mídia e eco das próprias
  respostas. Teste com número fictício: ignorado (sem envio).
- BOTÂNICO — Central: modo suporte e botão "Encerrar suporte agora".

## 2026-11-27 — lote instalado no HA (aprovado pelo Theo)

- Helpers: `input_select.botanico_modo_de_execucao_fisica` (inicia e volta
  para `simulado`), `input_boolean.botanico_suspender_acoes_autonomas`,
  `input_boolean.portao_fotocelula_instalada_e_validada_so_o_theo`,
  `input_text.botanico_ultimo_evento`.
- Automação "Botânico — avisar o Theo quando modo/segurança mudar".
- Painel admin novo `botanico-central` (só administradores).
- Painel do hóspede: avatar do chat trocado pelo mascote oficial (imagem via
  jsDelivr fixada no commit). Backup do painel salvo no HA antes.
  Conferido pelo Theo no painel: exibindo corretamente.
- Agente do hóspede: prompt v2 aplicado (identidade do mascote), sem acesso
  a dispositivos. Backup salvo no HA antes.
- Integração Downloader (pasta `/config/pyscript`) e pyscript com
  `allow_all_imports`. Núcleo em `/config/pyscript/modules/botanico/`,
  app em `/config/pyscript/botanico_v2.py`. Rodando em modo SIMULADO;
  teste silencioso por evento aprovado (sem LLM, sem notificação).
- NÃO feito: chat do painel após o check-out (inviável: o check-out troca a
  senha e derruba a sessão do hóspede). Ver pendências.

## 2026-11-27 — mascote e agente do hóspede v2 (preparado)

- Mascote oficial em `botanico/assets/mascote/` (avatar redondo, quadrado,
  corpo inteiro transparente); artefato de brilho removido.
- Identidade/personalidade em `botanico/knowledge/persona.md`.
- Novo prompt do agente do hóspede em `botanico/ha/prompt_hospede_v2.md`
  (não aplicado; dados privados entram só no HA).

## 2026-11-27 — alterações no HA autorizadas pelo Theo

- Agente de conversa do hóspede: removido o acesso a dispositivos (Assist).
  Prompt e modelo intactos. Backup de edição salvo no HA antes da mudança.
  O agente atual será substituído pela versão nova (Botânico v2 + mascote).
- Novo: contador `counter.botanico_hospede_mensagens_recebidas_no_painel` e
  automação "Botânico Hóspede — registrar uso do chat do painel" (só
  registra pergunta e resposta no Diário de bordo; não controla nada).

## 2026-11-27 — v0.1 (simulação)

- Diagnóstico da infraestrutura (somente leitura no HA; nada alterado).
- Núcleo determinístico: política, intertravamentos do portão, identidade
  com janela de suporte de saída, classificador local, auditoria com
  redação de segredos, protocolo de saída assistida com verificação.
- Simulador do hardware real e 28 cenários da Fase 7 (todos aprovados).
- Adaptador pyscript e pacote HA escritos — **não instalados**.
- Documentação em `docs/botanico/`.
- Nenhuma alteração em produção (HA ou site).

## 06/12/2026 — Painel: aba Gestão de Hóspede no estilo vidro (A+B)
- Cartões de acesso Oliva/Terracota: fundo vidro na cor de cada quarto + logo do quarto
  (patch `manutencao/zz_cartoes_vidro.py`, backup em `/config/botanico/backup_dash_20261206/`).
- Cabeçalho da aba em vidro com emblema provisório (chave + folha), até chegarem os emblemas do ChatGPT.
- "Prorrogar saída" e "Alertas de reserva" viraram um display único: relógio estilo LCD por quarto,
  botão PRORROGAR com confirmação, alerta de reserva piscando (toque = "vi a reserva", segurar = detalhes).
- Emblemas das abas (feitos no ChatGPT) convertidos para WebP e instalados em `/config/www/casa-botanica/emblemas/`
  (redondos 192 px no cabeçalho; faixas 768×192 guardadas). Aplicados no cabeçalho de 11 abas.
  Início e Natal ficaram de fora (cabeçalho especial) até o Theo decidir.
- Aba Início: nova seção "Todas as áreas" com 12 botões retangulares (faixas) que levam a cada aba.
