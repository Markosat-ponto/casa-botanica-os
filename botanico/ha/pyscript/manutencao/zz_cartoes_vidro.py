"""Visual vidro líquido dos cartões de acesso Oliva/Terracota no painel (06/12/2026, Claude).
Fundo vidro na cor de cada quarto + logo do quarto. Backup antes; idempotente."""

PATCHES = {
 "/config/www/casa-botanica-hospedes/oliva-admin-card.js": [
  [
   "h2{font-size:16px;letter-spacing:1px;margin:0 0 8px;color:#e7ad80}",
   "h2{font-size:16px;letter-spacing:1px;margin:0 0 8px;color:#e3efb4}ha-card::before{content:\"\";position:absolute;left:0;right:0;top:0;height:46%;background:linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,0));pointer-events:none}.cb-head{display:flex;align-items:center;gap:14px;margin:-6px 0 8px}.cb-logo{height:62px;width:auto;flex:none;filter:drop-shadow(0 3px 8px rgba(0,0,0,.45))}"
  ],
  [
   "ha-card{border-radius:20px;padding:22px;background:linear-gradient(145deg,#141b12,#262417);border:1px solid #bd825d88;",
   "ha-card{position:relative;overflow:hidden;border-radius:22px;padding:22px;background:linear-gradient(150deg,rgba(150,165,82,.52),rgba(86,102,36,.58) 50%,rgba(24,31,10,.90));backdrop-filter:blur(18px) saturate(150%);-webkit-backdrop-filter:blur(18px) saturate(150%);border:1px solid rgba(255,255,255,.24);box-shadow:inset 0 1px 0 rgba(255,255,255,.30),inset 0 -24px 48px rgba(0,0,0,.20),0 12px 32px rgba(0,0,0,.38);"
  ],
  [
   "<h2>",
   "<div class=\"cb-head\"><img class=\"cb-logo\" src=\"/local/casa-botanica-hospedes/assets/logo-quarto-oliva-transparente.png\" alt=\"\"><h2>"
  ],
  [
   "</h2>",
   "</h2></div>"
  ]
 ],
 "/config/www/casa-botanica-hospedes/terracota-admin-card.js": [
  [
   "h2{font-size:16px;letter-spacing:1px;margin:0 0 8px;color:#e7ad80}",
   "h2{font-size:16px;letter-spacing:1px;margin:0 0 8px;color:#ffd2b6}ha-card::before{content:\"\";position:absolute;left:0;right:0;top:0;height:46%;background:linear-gradient(180deg,rgba(255,255,255,.12),rgba(255,255,255,0));pointer-events:none}.cb-head{display:flex;align-items:center;gap:14px;margin:-6px 0 8px}.cb-logo{height:62px;width:auto;flex:none;filter:drop-shadow(0 3px 8px rgba(0,0,0,.45))}"
  ],
  [
   "ha-card{border-radius:20px;padding:22px;background:linear-gradient(145deg,#141b12,#262417);border:1px solid #bd825d88;",
   "ha-card{position:relative;overflow:hidden;border-radius:22px;padding:22px;background:linear-gradient(150deg,rgba(226,140,96,.52),rgba(156,70,40,.60) 50%,rgba(48,18,9,.90));backdrop-filter:blur(18px) saturate(150%);-webkit-backdrop-filter:blur(18px) saturate(150%);border:1px solid rgba(255,255,255,.24);box-shadow:inset 0 1px 0 rgba(255,255,255,.30),inset 0 -24px 48px rgba(0,0,0,.20),0 12px 32px rgba(0,0,0,.38);"
  ],
  [
   "<h2>",
   "<div class=\"cb-head\"><img class=\"cb-logo\" src=\"/local/casa-botanica-hospedes/assets/logo-quarto-terracota-transparente.png\" alt=\"\"><h2>"
  ],
  [
   "</h2>",
   "</h2></div>"
  ]
 ]
}

@pyscript_compile
def _aplicar(patches):
    import os, shutil
    rel = {}
    bk = "/config/botanico/backup_dash_20261206"
    os.makedirs(bk, exist_ok=True)
    for caminho, reps in patches.items():
        s = open(caminho, encoding="utf-8").read()
        if "cb-logo" in s:
            rel[caminho] = "ja_aplicado"
            continue
        destino = os.path.join(bk, os.path.basename(caminho) + ".orig")
        if not os.path.exists(destino):
            shutil.copy2(caminho, destino)
        novo = s
        for old, new in reps:
            c = novo.count(old)
            if c != 1:
                rel[caminho] = "ERRO: trecho encontrado %d vezes: %s" % (c, old[:50])
                break
            novo = novo.replace(old, new)
        else:
            tmp = caminho + ".tmp"
            open(tmp, "w", encoding="utf-8").write(novo)
            os.replace(tmp, caminho)
            rel[caminho] = "aplicado"
    return rel

@time_trigger("startup")
def cartoes_vidro_aplicar():
    rel = task.executor(_aplicar, PATCHES)
    ok = all(v in ("aplicado", "ja_aplicado") for v in rel.values())
    state.set("pyscript.cartoes_vidro", "ok" if ok else "erro", **{k.split("/")[-1].replace(".", "_").replace("-", "_"): v for k, v in rel.items()})
