"""Aplica a correção do portal do hóspede (06/12/2026, Claude): sessão sem teto
de 12 h, modo saída (1 abrir + 1 fechar) e prorrogar saída. Faz backup antes.
Roda uma vez ao carregar; se já aplicado, não faz nada. Pode ser apagado depois."""

PATCHES = {
"/config/pyscript/oliva_portal.py": [
[
"session = {\"end\": min(now + 43200, self.session_deadline()),",
"session = {\"end\": self.session_deadline(),"
],
[
"            if self.valid() and session[\"end\"] >= self.stay.get(\"end\", float(\"inf\")):\n                session[\"end\"] = max(session[\"end\"], self.session_deadline())",
"            if self.authorized():\n                session[\"end\"] = max(session[\"end\"], self.session_deadline())"
],
[
"                return {\"mode\": \"help\", \"controls_allowed\": False, \"csrf\": session[\"csrf\"],\n                        \"help_until\": self.stay[\"help_until\"], \"chat\": self.chat_snapshot(session)}",
"                return {\"mode\": \"help\", \"controls_allowed\": False, \"csrf\": session[\"csrf\"],\n                        \"help_until\": self.stay[\"help_until\"], \"chat\": self.chat_snapshot(session),\n                        \"exit\": self.exit_state()}"
],
[
"        def valid(self):",
"        def exit_state(self):\n            # Modo saída (regra do Theo): depois do fim do acesso, 1 abrir + 1 fechar.\n            opened = bool(self.stay.get(\"exit_opened\"))\n            return {\"open\": self.help_valid() and not opened,\n                    \"close\": self.help_valid() and opened and not self.stay.get(\"exit_closed\")}\n\n        async def exit_control(self, target):\n            st = self.exit_state()\n            if target == \"abrir\" and st[\"open\"]:\n                self.stay[\"exit_opened\"] = self.now()\n            elif target == \"fechar\" and st[\"close\"]:\n                self.stay[\"exit_closed\"] = self.now()\n            else:\n                raise PermissionError(\"saida_ja_utilizada\")\n            await self.store.async_save(self.stay)\n            result = await self.apply_control({\"action\": \"control\", \"target\": target}, guest=True)\n            await self.record_activity(\"control\", (\"Abrir\" if target == \"abrir\" else \"Fechar\") + \" portão (modo saída)\", \"comando enviado\")\n            return result\n\n        async def extend(self, end):\n            # Prorroga a saída sem trocar senha, sem derrubar sessão e sem gerar acesso novo.\n            async with self.lock:\n                start = self.stay.get(\"start\")\n                if not (self.stay.get(\"hash\") and self.stay.get(\"generation\") and isinstance(start, (int, float))):\n                    raise ValueError(\"sem_estadia_para_prorrogar\")\n                if not (self.valid() or self.help_valid()):\n                    raise ValueError(\"janela_encerrada_gere_novo_acesso\")\n                if not (end > self.now() and end > start and end <= self.now() + 3 * 86400):\n                    raise ValueError(\"horario_invalido\")\n                previous = self.stay.copy()\n                for key in (\"help_until\", \"exit_opened\", \"exit_closed\"):\n                    self.stay.pop(key, None)\n                self.stay.update(enabled=True, end=end)\n                await self.store.async_save(self.stay)\n                for session in self.sessions.values():\n                    if session.get(\"generation\") == self.stay.get(\"generation\"):\n                        session[\"end\"] = max(session[\"end\"], self.session_deadline())\n                self.access_event(\"prorrogado\", self.stay)\n                await self.record_activity(\"admin\", \"Saída prorrogada para \" + self.format_date(end))\n                return {\"ok\": True, **self.admin_state()}\n\n        def valid(self):"
],
[
"                if not self.controls_allowed():\n                    raise PermissionError(\"fora_do_horario_da_estadia\")\n                result = await self.apply_control(data, guest=True)",
"                if not self.controls_allowed():\n                    if self.help_valid() and data.get(\"target\") in self.GATE and set(data) <= {\"action\", \"target\"}:\n                        return await self.exit_control(data[\"target\"])\n                    raise PermissionError(\"fora_do_horario_da_estadia\")\n                result = await self.apply_control(data, guest=True)"
],
[
"                    if action == \"admin_close\" and not payload:",
"                    if action == \"admin_extend\" and set(payload) == {\"end\"}:\n                        return self.response(await self.extend(self.parse_date(payload[\"end\"])))\n                    if action == \"admin_close\" and not payload:"
],
[
"        raise ValueError(\"servico_invalido\")",
"        if call.service.endswith(\"_portal_prorrogar_saida\"):\n            if set(call.data) != {\"ate\"} or not isinstance(call.data[\"ate\"], str):\n                raise ValueError(\"informe_ate\")\n            ate = call.data[\"ate\"].strip()\n            tz = ZoneInfo(hass.config.time_zone)\n            if len(ate) <= 5:\n                h, m = ate.split(\":\")\n                local = datetime.now(tz).replace(hour=int(h), minute=int(m), second=0, microsecond=0)\n                end = local.timestamp()\n            else:\n                end = portal.parse_date(ate)\n            return await portal.extend(end)\n        raise ValueError(\"servico_invalido\")"
],
[
"for name in (\"gerar_acesso\", \"encerrar_acesso\", \"verificar_instalacao\"):",
"for name in (\"gerar_acesso\", \"encerrar_acesso\", \"verificar_instalacao\", \"prorrogar_saida\"):"
],
[
"        for service_name in (\"gerar_acesso\", \"encerrar_acesso\", \"verificar_instalacao\"):",
"        for service_name in (\"gerar_acesso\", \"encerrar_acesso\", \"verificar_instalacao\", \"prorrogar_saida\"):"
]
],
"/config/pyscript/terracota_portal.py": [
[
"session = {\"end\": min(now + 43200, self.session_deadline()),",
"session = {\"end\": self.session_deadline(),"
],
[
"            if self.valid() and session[\"end\"] >= self.stay.get(\"end\", float(\"inf\")):\n                session[\"end\"] = max(session[\"end\"], self.session_deadline())",
"            if self.authorized():\n                session[\"end\"] = max(session[\"end\"], self.session_deadline())"
],
[
"                return {\"mode\": \"help\", \"controls_allowed\": False, \"csrf\": session[\"csrf\"],\n                        \"help_until\": self.stay[\"help_until\"], \"chat\": self.chat_snapshot(session)}",
"                return {\"mode\": \"help\", \"controls_allowed\": False, \"csrf\": session[\"csrf\"],\n                        \"help_until\": self.stay[\"help_until\"], \"chat\": self.chat_snapshot(session),\n                        \"exit\": self.exit_state()}"
],
[
"        def valid(self):",
"        def exit_state(self):\n            # Modo saída (regra do Theo): depois do fim do acesso, 1 abrir + 1 fechar.\n            opened = bool(self.stay.get(\"exit_opened\"))\n            return {\"open\": self.help_valid() and not opened,\n                    \"close\": self.help_valid() and opened and not self.stay.get(\"exit_closed\")}\n\n        async def exit_control(self, target):\n            st = self.exit_state()\n            if target == \"abrir\" and st[\"open\"]:\n                self.stay[\"exit_opened\"] = self.now()\n            elif target == \"fechar\" and st[\"close\"]:\n                self.stay[\"exit_closed\"] = self.now()\n            else:\n                raise PermissionError(\"saida_ja_utilizada\")\n            await self.store.async_save(self.stay)\n            result = await self.apply_control({\"action\": \"control\", \"target\": target}, guest=True)\n            await self.record_activity(\"control\", (\"Abrir\" if target == \"abrir\" else \"Fechar\") + \" portão (modo saída)\", \"comando enviado\")\n            return result\n\n        async def extend(self, end):\n            # Prorroga a saída sem trocar senha, sem derrubar sessão e sem gerar acesso novo.\n            async with self.lock:\n                start = self.stay.get(\"start\")\n                if not (self.stay.get(\"hash\") and self.stay.get(\"generation\") and isinstance(start, (int, float))):\n                    raise ValueError(\"sem_estadia_para_prorrogar\")\n                if not (self.valid() or self.help_valid()):\n                    raise ValueError(\"janela_encerrada_gere_novo_acesso\")\n                if not (end > self.now() and end > start and end <= self.now() + 3 * 86400):\n                    raise ValueError(\"horario_invalido\")\n                previous = self.stay.copy()\n                for key in (\"help_until\", \"exit_opened\", \"exit_closed\"):\n                    self.stay.pop(key, None)\n                self.stay.update(enabled=True, end=end)\n                await self.store.async_save(self.stay)\n                for session in self.sessions.values():\n                    if session.get(\"generation\") == self.stay.get(\"generation\"):\n                        session[\"end\"] = max(session[\"end\"], self.session_deadline())\n                self.access_event(\"prorrogado\", self.stay)\n                await self.record_activity(\"admin\", \"Saída prorrogada para \" + self.format_date(end))\n                return {\"ok\": True, **self.admin_state()}\n\n        def valid(self):"
],
[
"                if not self.controls_allowed():\n                    raise PermissionError(\"fora_do_horario_da_estadia\")\n                result = await self.apply_control(data, guest=True)",
"                if not self.controls_allowed():\n                    if self.help_valid() and data.get(\"target\") in self.GATE and set(data) <= {\"action\", \"target\"}:\n                        return await self.exit_control(data[\"target\"])\n                    raise PermissionError(\"fora_do_horario_da_estadia\")\n                result = await self.apply_control(data, guest=True)"
],
[
"                    if action == \"admin_close\" and not payload:",
"                    if action == \"admin_extend\" and set(payload) == {\"end\"}:\n                        return self.response(await self.extend(self.parse_date(payload[\"end\"])))\n                    if action == \"admin_close\" and not payload:"
],
[
"        raise ValueError(\"servico_invalido\")",
"        if call.service.endswith(\"_portal_prorrogar_saida\"):\n            if set(call.data) != {\"ate\"} or not isinstance(call.data[\"ate\"], str):\n                raise ValueError(\"informe_ate\")\n            ate = call.data[\"ate\"].strip()\n            tz = ZoneInfo(hass.config.time_zone)\n            if len(ate) <= 5:\n                h, m = ate.split(\":\")\n                local = datetime.now(tz).replace(hour=int(h), minute=int(m), second=0, microsecond=0)\n                end = local.timestamp()\n            else:\n                end = portal.parse_date(ate)\n            return await portal.extend(end)\n        raise ValueError(\"servico_invalido\")"
],
[
"for name in (\"gerar_acesso\", \"encerrar_acesso\", \"verificar_instalacao\"):",
"for name in (\"gerar_acesso\", \"encerrar_acesso\", \"verificar_instalacao\", \"prorrogar_saida\"):"
],
[
"        for service_name in (\"gerar_acesso\", \"encerrar_acesso\", \"verificar_instalacao\"):",
"        for service_name in (\"gerar_acesso\", \"encerrar_acesso\", \"verificar_instalacao\", \"prorrogar_saida\"):"
]
],
"/config/www/casa-botanica-hospedes/oliva.html": [
[
"<section id=\"botanico-chat\"",
"<section id=\"exit-section\" class=\"section gate-section\" hidden><h2>Saída</h2><p id=\"exit-text\" class=\"muted\" style=\"color:#fff1df\">Seu acesso ao quarto terminou. Você ainda pode abrir o portão uma vez para sair e depois fechá-lo.</p><div class=\"gate-buttons\"><button type=\"button\" class=\"primary\" data-exit=\"abrir\">Abrir portão para sair</button><button type=\"button\" class=\"secondary\" data-exit=\"fechar\">Fechar portão</button></div></section>\n<section id=\"botanico-chat\""
],
[
"function showLogin(){",
"function showLogin(){$('exit-section').hidden=true;"
],
[
"function render(value){if(!management&&value.mode==='help'){state=value;csrf=value.csrf;$('login-panel').hidden=true;$('room').hidden=true;$('logout').hidden=false;renderChat(value.chat,'help');return}",
"function render(value){if(!management&&value.mode==='help'){state=value;csrf=value.csrf;$('login-panel').hidden=true;$('room').hidden=true;$('logout').hidden=false;renderExit(value.exit);renderChat(value.chat,'help');return}$('exit-section').hidden=true;"
],
[
"async function run(fn){",
"function renderExit(ex){ex=ex||{};const any=!!(ex.open||ex.close);$('exit-section').hidden=!any;document.querySelector('[data-exit=abrir]').disabled=busy||!ex.open;document.querySelector('[data-exit=fechar]').disabled=busy||!ex.close;$('exit-text').textContent=ex.open?'Seu acesso ao quarto terminou. Você ainda pode abrir o portão uma vez para sair e depois fechá-lo.':'Portão aberto para a sua saída. Depois de passar, toque em Fechar portão. Obrigado pela estadia!'}\ndocument.querySelectorAll('[data-exit]').forEach(b=>b.addEventListener('click',()=>{if(!busy&&confirm(b.dataset.exit==='abrir'?'Abrir o portão para sair? Só é possível uma vez.':'Fechar o portão agora?'))control({target:b.dataset.exit})}));\nasync function run(fn){"
]
],
"/config/www/casa-botanica-hospedes/terracota.html": [
[
"<section id=\"botanico-chat\"",
"<section id=\"exit-section\" class=\"section gate-section\" hidden><h2>Saída</h2><p id=\"exit-text\" class=\"muted\" style=\"color:#fff1df\">Seu acesso ao quarto terminou. Você ainda pode abrir o portão uma vez para sair e depois fechá-lo.</p><div class=\"gate-buttons\"><button type=\"button\" class=\"primary\" data-exit=\"abrir\">Abrir portão para sair</button><button type=\"button\" class=\"secondary\" data-exit=\"fechar\">Fechar portão</button></div></section>\n<section id=\"botanico-chat\""
],
[
"function showLogin(){",
"function showLogin(){$('exit-section').hidden=true;"
],
[
"function render(value){if(!management&&value.mode==='help'){state=value;csrf=value.csrf;$('login-panel').hidden=true;$('room').hidden=true;$('logout').hidden=false;renderChat(value.chat,'help');return}",
"function render(value){if(!management&&value.mode==='help'){state=value;csrf=value.csrf;$('login-panel').hidden=true;$('room').hidden=true;$('logout').hidden=false;renderExit(value.exit);renderChat(value.chat,'help');return}$('exit-section').hidden=true;"
],
[
"async function run(fn){",
"function renderExit(ex){ex=ex||{};const any=!!(ex.open||ex.close);$('exit-section').hidden=!any;document.querySelector('[data-exit=abrir]').disabled=busy||!ex.open;document.querySelector('[data-exit=fechar]').disabled=busy||!ex.close;$('exit-text').textContent=ex.open?'Seu acesso ao quarto terminou. Você ainda pode abrir o portão uma vez para sair e depois fechá-lo.':'Portão aberto para a sua saída. Depois de passar, toque em Fechar portão. Obrigado pela estadia!'}\ndocument.querySelectorAll('[data-exit]').forEach(b=>b.addEventListener('click',()=>{if(!busy&&confirm(b.dataset.exit==='abrir'?'Abrir o portão para sair? Só é possível uma vez.':'Fechar o portão agora?'))control({target:b.dataset.exit})}));\nasync function run(fn){"
]
]
}

@pyscript_compile
def _aplicar(patches):
    import os, shutil, time
    rel = {}
    bk = "/config/botanico/backup_portal_20261206"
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
def portal_saida_patch_aplicar():
    rel = task.executor(_aplicar, PATCHES)
    ok = all(v in ("aplicado", "ja_aplicado") for v in rel.values())
    state.set("pyscript.portal_saida_patch", "ok" if ok else "erro", **{k.split("/")[-1]: v for k, v in rel.items()})
