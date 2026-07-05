# Agente de Conformidade de Portas (IFC + Agno + ifcopenshell)

Trabalho indivídual da unidade curricular "Construção de um agente de IA para IFC" — Master de IA no sector AECO, Zigurat Institute of Technology.

## Objectivo

Agente de IA que audita a conformidade de todas as `IfcDoor` de um modelo
IFC em dois critérios que, em conjunto, são críticos para a segurança de
vida e inclusão num edifício:

1. **Acessibilidade** — largura da porta (`OverallWidth`) vs. mínimo
   configurável (por omissão 0.77 m, valor indicativo do DL 163/2006).
2. **Classificação corta-fogo** — existência de
   `Pset_DoorCommon.FireRating`, cruzando a porta com a parede que a aloja
   (`IfcRelFillsElement` → `IfcRelVoidsElement`) e o
   `Pset_WallCommon.IsExternal`, para distinguir portas exteriores (não
   aplicável) de interiores (exigível).

O modelo de exemplo (`SIMPLE_HOUSE.ifc`) **não tem** estas classificações
definidas — como é comum em modelos reais. Por isso o agente não se limita
a ler dados: **detecta lacunas** e pode **escrever de volta no IFC** uma
classificação recomendada, gerando um novo ficheiro `_verificado.ifc`.

> ⚠️ Os valores mínimos (0.77 m, "EI 30") são parametrizáveis e de
> carácter académico. Não substituem projectista licenciado de
> acessibilidades ou de SCIE.

## Arquitectura (padrão "skill" das aulas)

O agente **não** tem a lógica de negócio embutida. Tem apenas duas
ferramentas genéricas:

1. `ler_skill()` — lê o `SKILL.md`, onde estão as **regras** de
   verificação, os **scripts** disponíveis e as instruções de
   interpretação;
2. `executar_script(nome, argumentos)` — corre o script Python indicado
   e devolve o output ao LLM.

```
Utilizador (Agent UI, porta 3000)
        │
        ▼
Agente Agno (AgentOS, porta 7777) ── LLM (Anthropic Claude)
        │ 1º lê SKILL.md          │ 2º executa script
        ▼                          ▼
skills/dl163_scie_portas/SKILL.md  skills/dl163_scie_portas/scripts/*.py
                                          │ (ifcopenshell)
                                          ▼
                                 models/SIMPLE_HOUSE.ifc
```

| Script | O que faz |
|---|---|
| `verificar_portas_ifc.py` | Lê o IFC e reporta acessibilidade + corta-fogo + portas críticas |
| `aplicar_classificacao_ifc.py` | Escreve FireRating e Pset_ComplianceCheck num novo ficheiro IFC |

Ambos aceitam argumentos opcionais `[caminho_ifc] [largura_minima_m]` e
podem ser corridos autonomamente, sem o agente (útil para debug).

## Estrutura do repositório

```
agente-conformidade-portas/
├── agent.py                                # Agente Agno + AgentOS
├── skills/
│   └── dl163_scie_portas/
│       ├── SKILL.md                        # Regras + instruções (lido pelo agente)
│       └── scripts/
│           ├── verificar_portas_ifc.py     # Leitura/auditoria
│           └── aplicar_classificacao_ifc.py# Escrita no IFC
├── models/
│   └── SIMPLE_HOUSE.ifc                    # Modelo de exemplo
├── requirements.txt
├── .env.example
└── README.md
```

## Instalação e execução — passo a passo

Ver a secção "TO-DO" abaixo (ou o ficheiro TODO.md) com todos os passos
por ordem e onde executar cada um.

## Exemplos de perguntas para o vídeo

- "Verifica a conformidade de todas as portas do modelo."
- "Quais portas ainda não têm classificação corta-fogo?"
- "E se o mínimo de largura fosse 0.90 m, quantas portas falhariam?"
- "Aplica a verificação e grava um novo ficheiro IFC com os resultados."

## Conceitos das aulas aplicados

- **Propriedades**: `get_psets`, `get_pset`, `add_pset`, `edit_pset`
  (Pset_DoorCommon, Pset_WallCommon, Pset customizado `Pset_ComplianceCheck`).
- **Relações/containers**: navegação
  `IfcDoor → IfcRelFillsElement → IfcOpeningElement → IfcRelVoidsElement → IfcWall`.
- **Agente com skill**: arquitectura LLM + Agent + Skill (SKILL.md + .py)
  + IFC da Live Session 4, com framework Agno.

## Limitações conhecidas

- `OverallWidth` é a largura nominal do vão, não o vão livre útil (que
  desconta aro/guarnição). Em produção, calcular-se-ia a partir da
  geometria ou de `Qto_DoorBaseQuantities`.
- Várias paredes do modelo de exemplo não têm `Pset_WallCommon.IsExternal`,
  pelo que as portas correspondentes ficam como "dados insuficientes" —
  limitação dos dados de origem, correctamente reportada pelo agente.
- Regras corta-fogo simplificadas para fins didácticos; uma versão real
  cruzaria o tipo de compartimento via `IfcRelSpaceBoundary`.
