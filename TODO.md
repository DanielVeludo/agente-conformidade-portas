# TO-DO — Pôr o agente a correr do zero

Legenda de "onde executar":
- 💻 **Terminal** = terminal do PC ou terminal integrado do VS Code (é indiferente,
  são a mesma coisa; o do VS Code é mais cómodo porque já abre na pasta do projecto)
- 🌐 **Browser** = navegador
- 📝 **VS Code** = editor de texto
- ☁️ **GitHub** = site do GitHub (nada corre "dentro" do GitHub — ele só aloja o código)

---

## Fase 1 — Preparar o projecto localmente

- [ ] **1.** Extrair o ZIP para uma pasta do PC (ex. `C:\Projectos\agente-conformidade-portas`)
      — 💻 explorador de ficheiros

- [ ] **2.** Abrir a pasta no VS Code (`File > Open Folder`) — 📝 VS Code

- [ ] **3.** Criar o ambiente virtual — 💻 Terminal (na raiz do projecto):
      ```
      python -m venv venv
      ```

- [ ] **4.** Activar o ambiente virtual — 💻 Terminal:
      - Windows (PowerShell): `venv\Scripts\Activate.ps1`
      - Windows (cmd): `venv\Scripts\activate.bat`
      - Linux/Mac: `source venv/bin/activate`
      (deves ver `(venv)` no início da linha do terminal)

- [ ] **5.** Instalar as dependências — 💻 Terminal:
      ```
      pip install -r requirements.txt
      ```

- [ ] **6.** Criar o ficheiro `.env` — 📝 VS Code:
      copiar `.env.example` para um novo ficheiro chamado `.env` e preencher:
      ```
      ANTHROPIC_API_KEY=sk-ant-...a_tua_chave...
      ```
      (a chave obtém-se em https://console.anthropic.com/settings/keys)

---

## Fase 2 — Testar os scripts sem o agente (verificação rápida)

- [ ] **7.** Correr o script de verificação sozinho — 💻 Terminal:
      ```
      python skills/dl163_scie_portas/scripts/verificar_portas_ifc.py
      ```
      Deve listar as 6 portas do SIMPLE_HOUSE.ifc com o resumo no fim.
      Se isto funcionar, o ifcopenshell está OK.

---

## Fase 3 — Arrancar o backend (agente Agno / AgentOS)

- [ ] **8.** Arrancar o agente — 💻 Terminal (com o venv activo):
      ```
      python agent.py
      ```
      Deve aparecer o AgentOS a correr em `http://localhost:7777`.
      **Deixa este terminal aberto** — é o servidor.

- [ ] **9.** (Opcional) Confirmar que está vivo — 🌐 Browser:
      abrir `http://localhost:7777/docs` (documentação da API do AgentOS).

---

## Fase 4 — Arrancar a interface (Agent UI)

> Requisito: node.js instalado (https://nodejs.org). Verificar com `node -v`.

- [ ] **10.** Num **segundo terminal** (novo separador no VS Code:
      `Terminal > New Terminal`), na raiz do projecto — 💻 Terminal:
      ```
      npx create-agent-ui@latest
      ```
      (aceitar as perguntas por omissão; cria a pasta `agent-ui/`)

- [ ] **11.** Entrar na pasta e arrancar — 💻 Terminal:
      ```
      cd agent-ui
      npm run dev
      ```

- [ ] **12.** Abrir a interface — 🌐 Browser: `http://localhost:3000`

- [ ] **13.** Na barra lateral esquerda da Agent UI, confirmar/editar o
      endpoint para `http://localhost:7777` e ligar — 🌐 Browser.
      O "Agente de Conformidade de Portas" deve aparecer na lista.

---

## Fase 5 — Testar o agente (e gravar o vídeo)

- [ ] **14.** Fazer as perguntas de demonstração — 🌐 Browser (Agent UI):
      1. "Verifica a conformidade de todas as portas do modelo."
         → o agente deve ler o SKILL.md e correr `verificar_portas_ifc.py`
      2. "E se o mínimo de largura fosse 0.90 m?"
         → deve voltar a correr o script com argumento `0.90`
      3. "Aplica a verificação e grava os resultados no IFC."
         → deve correr `aplicar_classificacao_ifc.py` e indicar o novo ficheiro

- [ ] **15.** (Para o vídeo) Mostrar o ficheiro gerado
      `models/SIMPLE_HOUSE_verificado.ifc` num visualizador IFC
      (ex. Bonsai/Blender) com os novos Psets `Pset_ComplianceCheck`
      e `Pset_DoorCommon.FireRating` nas portas — 📝 Blender/visualizador.

- [ ] **16.** Gravar o ecrã durante os passos 14–15 (ex. OBS Studio,
      ou gravador do Windows: Win+G).

---

## Fase 6 — Publicar no GitHub

> Nada corre no GitHub — ele apenas aloja o código para o professor aceder.

- [ ] **17.** Criar um repositório novo (ex. `agente-conformidade-portas`)
      — ☁️ GitHub (botão "New repository"; pode ser público ou privado
      com o professor como colaborador).

- [ ] **18.** Na raiz do projecto — 💻 Terminal:
      ```
      git init
      git add .
      git commit -m "Agente de conformidade de portas IFC (Agno + ifcopenshell)"
      git branch -M main
      git remote add origin https://github.com/O_TEU_USER/agente-conformidade-portas.git
      git push -u origin main
      ```

- [ ] **19.** Confirmar no browser que o `.env` **não** foi enviado
      (o `.gitignore` já o exclui — nunca publiques a tua chave API!) — ☁️ GitHub.

- [ ] **20.** Entregar: link do repositório + vídeo (ou ZIP com ambos,
      conforme o enunciado).

---

## Resolução de problemas rápida

| Sintoma | Causa provável | Solução |
|---|---|---|
| `ModuleNotFoundError: ifcopenshell` | venv não activo | repetir passo 4 |
| Erro "ANTHROPIC_API_KEY não está definida" | `.env` em falta ou mal nomeado | repetir passo 6 (o ficheiro chama-se exactamente `.env`) |
| Agent UI não encontra o agente | backend não está a correr | confirmar que o passo 8 está activo noutro terminal |
| `npx` não reconhecido | node.js não instalado | instalar de https://nodejs.org e reabrir o terminal |
| Porta 7777 ocupada | outra instância a correr | fechar o processo antigo ou mudar `port=7777` no agent.py |
