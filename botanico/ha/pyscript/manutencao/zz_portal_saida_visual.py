"""Ajuste visual do modo saída (06/12/2026, Claude): bloco Saída logo abaixo do
Botânico e aviso piscando. Backup antes; se já aplicado, não faz nada."""

PATCHES = {
"/config/www/casa-botanica-hospedes/oliva.html": [
[
"<section id=\"exit-section\" class=\"section gate-section\" hidden><h2>Saída</h2><p id=\"exit-text\" class=\"muted\" style=\"color:#fff1df\">Seu acesso ao quarto terminou. Você ainda pode abrir o portão uma vez para sair e depois fechá-lo.</p><div class=\"gate-buttons\"><button type=\"button\" class=\"primary\" data-exit=\"abrir\">Abrir portão para sair</button><button type=\"button\" class=\"secondary\" data-exit=\"fechar\">Fechar portão</button></div></section>\n",
""
],
[
"<section id=\"login-panel\">",
"<section id=\"exit-section\" class=\"section gate-section\" hidden><h2>Saída</h2><p id=\"exit-text\" class=\"muted\" style=\"color:#fff1df\">Seu acesso ao quarto terminou. Você ainda pode abrir o portão uma vez para sair e depois fechá-lo.</p><div class=\"gate-buttons\"><button type=\"button\" class=\"primary\" data-exit=\"abrir\">Abrir portão para sair</button><button type=\"button\" class=\"secondary\" data-exit=\"fechar\">Fechar portão</button></div></section>\n<section id=\"login-panel\">"
],
[
"</style>",
"@keyframes cb-pisca{0%,100%{opacity:1}50%{opacity:.3}}#exit-text{animation:cb-pisca 1.3s ease-in-out infinite;font-weight:600}\n</style>"
]
],
"/config/www/casa-botanica-hospedes/terracota.html": [
[
"<section id=\"exit-section\" class=\"section gate-section\" hidden><h2>Saída</h2><p id=\"exit-text\" class=\"muted\" style=\"color:#fff1df\">Seu acesso ao quarto terminou. Você ainda pode abrir o portão uma vez para sair e depois fechá-lo.</p><div class=\"gate-buttons\"><button type=\"button\" class=\"primary\" data-exit=\"abrir\">Abrir portão para sair</button><button type=\"button\" class=\"secondary\" data-exit=\"fechar\">Fechar portão</button></div></section>\n",
""
],
[
"<section id=\"login-panel\">",
"<section id=\"exit-section\" class=\"section gate-section\" hidden><h2>Saída</h2><p id=\"exit-text\" class=\"muted\" style=\"color:#fff1df\">Seu acesso ao quarto terminou. Você ainda pode abrir o portão uma vez para sair e depois fechá-lo.</p><div class=\"gate-buttons\"><button type=\"button\" class=\"primary\" data-exit=\"abrir\">Abrir portão para sair</button><button type=\"button\" class=\"secondary\" data-exit=\"fechar\">Fechar portão</button></div></section>\n<section id=\"login-panel\">"
],
[
"</style>",
"@keyframes cb-pisca{0%,100%{opacity:1}50%{opacity:.3}}#exit-text{animation:cb-pisca 1.3s ease-in-out infinite;font-weight:600}\n</style>"
]
]
}

@pyscript_compile
def _aplicar(patches):
    import os, shutil, time
    rel = {}
    bk = "/config/botanico/backup_portal_20261206b"
    os.makedirs(bk, exist_ok=True)
    for caminho, reps in patches.items():
        s = open(caminho, encoding="utf-8").read()
        if all(new in s for old, new in reps if new):
            rel[caminho] = "ja_aplicado"
            continue
        destino = os.path.join(bk, os.path.basename(caminho) + ".orig")
        if not os.path.exists(destino):
            shutil.copy2(caminho, destino)
        novo = s
        for old, new in reps:
            c = novo.count(old)
            if c != 1:
                rel[caminho] = "ERRO: trecho encontrado %d vezes: %s" % (c, old[:60])
                break
            novo = novo.replace(old, new)
        else:
            tmp = caminho + ".tmp"
            open(tmp, "w", encoding="utf-8").write(novo)
            os.replace(tmp, caminho)
            rel[caminho] = "aplicado"
    return rel

@time_trigger("startup")
def portal_saida_visual_aplicar():
    rel = task.executor(_aplicar, PATCHES)
    ok = all(v in ("aplicado", "ja_aplicado") for v in rel.values())
    state.set("pyscript.portal_saida_visual", "ok" if ok else "erro", **{k.split("/")[-1]: v for k, v in rel.items()})
