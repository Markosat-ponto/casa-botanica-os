# Memória do projeto BOTÂNICO — ler antes de qualquer coisa

Arquivo lido automaticamente pelo Claude Code ao abrir este repositório.
Serve para nenhuma IA (Claude, Codex, ChatGPT) fazer o Theo repetir o que já
foi decidido. Atualize aqui sempre que algo for combinado.
**Repositório público:** nada de senha, token, código de acesso, telefone,
endereço, Wi-Fi, IP ou detalhe de vulnerabilidade neste arquivo.

## Equipamentos (confirmado pelo Theo)

- **All in one (PC Positivo)** = o computador onde roda o Home Assistant OS.
  O Theo fala por voz e a transcrição costuma sair "Auione" ou "Albione":
  é este computador.
- **Satélite de voz no All in one NÃO funciona.** Funciona um pouco e para. Isso
  acontece há quase um ano. **Não propor, não testar e não "consertar" esse
  satélite de novo.** Não sugerir falar com o Botânico por ele.
- **TV Box da sala:** Android 7.1.2, navegador interno antigo (Chrome 55),
  com Fully Kiosk instalado e **sem** Fully PLUS. Hoje é só tela: mostra
  `/local/botanico-tela/index.html` (mascote, hora, data, clima), sem
  login e sem botão nenhum.
- TV Box: o "Launch on Boot" do Fully **não** abre o app sozinho ao ligar
  (testado 07/12). Solução grátis: Fully como app de tela inicial (Home).
- TV Box: Theo ligou um **microfone USB** nela em 07/12. **Funciona**: a busca
  por voz do Google na TV Box escutou (o microfone foi ativado nas configurações).
- TV Box tem **Play Store**. Theo usa **mouse e teclado** nela (não controle);
  a tecla Windows faz papel de botão Home.
- Candidato a app de voz na TV Box: **Ava Pro (knoop7/Ava-Pro, v0.7.8, APK
  único `Ava-0.7.8-release.apk`, Android 5 a 16)**, satélite de voz
  do Home Assistant via ESPHome, com suporte declarado a Android antigo
  (API 21+). App da comunidade, não oficial; instalar por APK do GitHub.
  O Ava original (brownard) exige Android 8, não serve.
- **07/12: Ava Pro instalado na TV Box e adicionado ao Home Assistant**
  (satélite `assist_satellite.tvbox_5g_0117_voice_assistant_satelite_assist`,
  assistente "BOTANICO — legado protegido", palavra "Hey Jarvis"). A tela da
  sala segue esse satélite. APK fica em `/local/ava.apk` (pyscript zz_ava_apk).
  **Decisão: NÃO ativar "Permitir que o dispositivo execute ações do Home
  Assistant"** para o Ava (app da comunidade com root poderia chamar qualquer
  serviço, inclusive o portão). A voz funciona sem isso; perdem-se só extras
  do Ava (volume, previsão na tela, atalhos).
- **07/12: Ava ouve o "Hey Jarvis", mas o áudio depois chega mudo no HA** ("voz detectada sem texto").
  Causa provável confirmada por versão: bug do **HA 2026.12.0** com o Ava (knoop7/Ava-Pro issue #271:
  o Ava não envia `volume_multiplier` e o HA multiplica o áudio por zero). Não é o microfone nem a TV Box.
  Volume do microfone e troca de motor (openWakeWord) não resolveram; motor voltou para microWakeWord.
  Solução: esperar atualização do HA (2026.12.x) ou do Ava e testar de novo. O Google na TV Box para
  de ouvir enquanto o Ava roda (Android 7 só deixa um app usar o microfone): normal.
- Tela da sala calcula a hora de Brasília sozinha (fuso da TV Box estava em Portugal).
- **07/12: Claude entra na TV Box pelo HA** (integração Android Debug Bridge, entidade
  `media_player.android_tv_*`, serviço `androidtv.adb_command`; a TV Box tem root via `su`).
  Theo ligou "Internet Adb" nas Opções do desenvolvedor. Feito por ADB: Fully virou a tela inicial
  (abre sozinho ao ligar); desativados (reversível com `pm enable`): Google voz (katniss, disputava o
  microfone), atualizador Adups FOTA, stresstest, loja Flymarket. YouTube e Play Store mantidos.
  TV Box é rk322x com ~1 GB de RAM real. Usar ADB antes de pedir qualquer clique ao Theo.
  Mesmo com Fully como tela inicial, ao ligar a TV Box abre o launcher de fábrica; a automação
  "TV Box da sala: voltar para a tela do Botânico" traz o Fully após 2 min. O Ava não liga sozinho
  após reiniciar (07/12, a verificar). Comandos ADB pelo HA caem com mais de ~9 s: manter curtos.
  RAM no limite (~40 MB livres). RAM é soldada; a caixa/anúncio mostra números falsos (256 GB etc.).
  zram de fábrica falhava (lz4 sem suporte); ligado 384 MB com lzo. Automação "TV Box da sala:
  ligar memória comprimida (zram)" religa após cada reinício.
  **NUNCA usar `input tap` por ADB nesta TV Box:** derruba o sistema (NullPointerException no
  InputManager do system_server) e ela reinicia. Foi isso que causou os 2 reinícios de 07/12.
  Para voltar ao mascote use `am start -a android.intent.action.MAIN -c android.intent.category.HOME`.
  Com o Fully como tela inicial, apertar Home/tecla Windows no próprio Fully abre "Switch Kiosk Mode off?":
  resposta é sempre **NO** (YES devolve a tela inicial de fábrica).
- **A TV Box (R$40, comprada 06/12) é a cabeça DEFINITIVA do totem, se der certo.** Está na TV da sala
  só durante o teste; depois vai ligada ao **monitor do quarto, Samsung antigo** (webcam, microfone, entrada de rede,
  HDMI, USB). Não arriscar estragar a TV Box. A TV Box tem entrada de rede (cabo). Chip Wi-Fi: SSV6x5x
  (mal suportado no Linux/Armbian). Theo **não quer comprar nada** (nem celular): não sugerir compra.
- **Monitor do totem (fotos 07/12):** Samsung SyncMaster com câmera 1.3M, MIC e alto-falantes embutidos
  (modelo exato não confirmado; parece da linha 2263DX). Entradas atrás: HDMI (afundado, carcaça colada),
  **DVI IN**, RGB IN (VGA) e **USB tipo B** (sobe para o computador); na lateral: fone, MIC e 2 USB.
  O monitor liga e mostra o menu ("Verif. cabo de sinal"). Plano: imagem por **HDMI→DVI** (cabo/adaptador
  passivo) e **cabo USB A-B (tipo impressora)** da TV Box ao monitor para câmera, microfone e som
  (a reconhecer no Android 7, a testar). DVI não leva áudio; o som iria pelo USB.
  **08/12: TV Box ligada ao monitor pelo adaptador HDMI→DVI: imagem OK** (mascote aparece). Nessa hora a
  TV Box só via o receptor sem fio do mouse/teclado no USB (nem microfone USB, nem USB do monitor).
- Bolinha preta embaixo da TV da sala: não confirmado o que é (não supor).

## Plano combinado: voz do Botânico

**"Totem"** = como o Theo chama esse ponto do Botânico na sala: tela com o mascote
que ouve e fala com ele e com hóspedes. Hoje o totem é a TV da sala + TV Box + microfone USB + Ava.

O Botânico vai ouvir e falar por um **monitor que o Theo já tem, com webcam
e microfone**. O monitor fica ligado a um **celular Android velho ou a uma
TV Box**, que vira a "cabeça" do Botânico: tela com o mascote, microfone e
voz no mesmo lugar. O monitor provavelmente fica **na vertical**.

Ainda falta:
1. Ver se o celular velho ou a TV Box roda um app de satélite de voz do
   Home Assistant (Android 7 é limite). Testar antes de comprar qualquer coisa.
2. Definir qual aparelho vai no monitor.

## Regras de trabalho com o Theo

- **Regra de ouro (Theo, 07/12): se a IA consegue fazer, ela faz.** Antes de passar
  passo a passo ao Theo, verificar se dá para fazer daqui (Home Assistant, ADB, integrações).
  Só pedir ao Theo o que for fisicamente impossível de fazer de longe.
- Hóspede tem **Wi-Fi próprio, separado** da rede da casa (TV Box, Home Assistant).
- Theo é leigo: fazer por ele. Quando só ele puder fazer, dar o passo a passo
  clique por clique.
- Pedir confirmação só para: apagar de vez, gastar dinheiro, enviar mensagem
  ou publicar em nome dele, acionar portão ou aparelho que afete hóspede
  (cachorros podem sair), senhas e dados financeiros.
- Backup antes de mexer no que funciona.
- Testes na casa: silenciosos, sem voz e sem som.
- Sem serviços pagos. Exceção aprovada: análise de foto da OpenAI no Vigia.
- Não supor que há hóspede ou não: perguntar quando importar.
- **Hóspede usa a casa normalmente** (decisão do Theo, 07/12): luz da sala, do quarto,
  do banheiro e aparelhos comuns são livres para o hóspede, por voz ou mensagem.
  Travas só no que o Theo pediu: portão/porta (cachorros), dinheiro, regras da casa,
  permissões do próprio Botânico. **Não inventar proteção extra além disso.**

## Onde está o resto

- Decisões e pendências: `docs/botanico/pendencias-e-decisoes.md`
- Histórico de mudanças: `docs/botanico/CHANGELOG.md`
- Arquitetura: `docs/botanico/arquitetura.md`
- Protocolos e permissões: `docs/botanico/protocolos-e-permissoes.md`
