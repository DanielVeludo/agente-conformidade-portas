# SKILL: dl163_scie_portas — Verificação de acessibilidade e corta-fogo de portas em IFC

## Objectivo

Auditar todas as portas (`IfcDoor`) de um modelo BIM no formato IFC em dois
critérios de segurança de vida e inclusão:

1. **Acessibilidade** — largura do vão da porta (`OverallWidth`) comparada
   com um mínimo legal.
2. **Compartimentação corta-fogo** — existência de classificação de
   resistência ao fogo (`Pset_DoorCommon.FireRating`) nas portas interiores.

## Regras de verificação

### Regra 1 — Acessibilidade (referência: DL 163/2006, valor indicativo)
- Largura mínima do vão: **0.77 m** (parametrizável).
- Porta com `OverallWidth >= 0.77` → **CONFORME**.
- Porta com `OverallWidth < 0.77` → **NÃO CONFORME**.
- Porta sem `OverallWidth` definido → **NÃO AVALIÁVEL** (lacuna de dados no
  modelo; deve ser reportada como tal, nunca assumida como conforme).

### Regra 2 — Corta-fogo (referência: RJ-SCIE, simplificação didáctica)
- A aplicabilidade depende da parede que aloja a porta, obtida por
  `IfcDoor → IfcRelFillsElement → IfcOpeningElement → IfcRelVoidsElement → IfcWall`,
  consultando `Pset_WallCommon.IsExternal`:
  - `IsExternal = True` → porta exterior → classificação **não aplicável**.
  - `IsExternal = False` → porta interior → **exige** `FireRating`; se não
    existir, recomendar **EI 30** (a confirmar por projectista SCIE).
  - Pset inexistente → **DADOS INSUFICIENTES** (reportar a lacuna).

### Regra 3 — Porta crítica
- Uma porta é **CRÍTICA** quando falha simultaneamente nos dois critérios:
  não acessível **E** interior sem classificação corta-fogo. Estas portas
  têm prioridade máxima de intervenção.

### Regra 4 — Escrita no modelo
- Ao aplicar os resultados no IFC, o ficheiro original **nunca** é
  alterado; é sempre gerada uma cópia com sufixo `_verificado`.
- Nas portas interiores sem classificação é escrito
  `Pset_DoorCommon.FireRating = "EI 30"`.
- Em todas as portas é escrito o Pset customizado `Pset_ComplianceCheck`
  com o resultado da auditoria e a data.

## Scripts disponíveis (executar a partir da raiz do projecto)

| Script | Quando usar | Comando |
|---|---|---|
| `verificar_portas_ifc.py` | Perguntas de análise/auditoria: "verifica as portas", "quais são acessíveis?", "há portas críticas?" | `python skills/dl163_scie_portas/scripts/verificar_portas_ifc.py [caminho_ifc] [largura_minima_m]` |
| `aplicar_classificacao_ifc.py` | Pedidos de escrita: "aplica a verificação", "grava os resultados no IFC" | `python skills/dl163_scie_portas/scripts/aplicar_classificacao_ifc.py [caminho_ifc] [largura_minima_m]` |

- Ambos os argumentos são opcionais. Por omissão usam
  `models/SIMPLE_HOUSE.ifc` e `0.77`.
- Para simular outro mínimo de largura (ex. 0.90 m), passar o segundo
  argumento: `... verificar_portas_ifc.py models/SIMPLE_HOUSE.ifc 0.90`.

## Instruções de interpretação para o agente

1. Antes de responder a qualquer pergunta de conformidade, **executa o
   script adequado** e baseia a resposta exclusivamente no output — nunca
   inventes larguras nem classificações.
2. Distingue sempre três situações: conforme, não conforme, e **lacuna de
   dados** (largura indefinida ou parede sem `IsExternal`). Lacunas de
   dados são um problema do modelo, não uma aprovação implícita.
3. Ao reportar, destaca primeiro as portas críticas, depois as não
   conformes, e por fim as lacunas de dados.
4. Deixa sempre claro que os valores mínimos (0.77 m, EI 30) são
   parametrizáveis e de carácter académico — não substituem projectista
   licenciado de acessibilidades ou de SCIE.
5. Responde em português europeu.
