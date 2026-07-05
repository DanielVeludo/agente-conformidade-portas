"""
agent.py
--------
Agente de IA (framework Agno) que audita a conformidade de portas num
modelo IFC (acessibilidade + corta-fogo), seguindo o padrão de "skills"
apresentado nas aulas:

    O agente NÃO tem a lógica de negócio embutida. Em vez disso:
      1. Lê o ficheiro skills/dl163_scie_portas/SKILL.md, onde estão as
         regras da verificação e a descrição dos scripts disponíveis;
      2. Executa o script Python adequado (ler dados / escrever no IFC)
         e interpreta o output para responder ao utilizador.

Como correr:
    1. pip install -r requirements.txt
    2. Copiar .env.example para .env e preencher ANTHROPIC_API_KEY
    3. python agent.py
    4. AgentOS disponível em http://localhost:7777
    5. Correr a Agent UI (npx create-agent-ui@latest) e ligar a esse endereço

Nota sobre a framework: a documentação mais recente do Agno substituiu a
classe "Playground" (usada nos exemplos mais antigos das aulas) por
"AgentOS". A lógica é a mesma: um objecto que agrupa os agentes e expõe
uma app FastAPI que a Agent UI (Next.js) consome.
"""

import os
import subprocess
import sys

from dotenv import load_dotenv

from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.anthropic import Claude
from agno.os import AgentOS

load_dotenv()

if not os.getenv("ANTHROPIC_API_KEY"):
    raise RuntimeError(
        "A variável de ambiente ANTHROPIC_API_KEY não está definida. "
        "Copia .env.example para .env e adiciona a tua chave da Anthropic."
    )

RAIZ = os.path.dirname(os.path.abspath(__file__))
PASTA_SKILL = os.path.join(RAIZ, "skills", "dl163_scie_portas")
PASTA_SCRIPTS = os.path.join(PASTA_SKILL, "scripts")


# ---------------------------------------------------------------------------
# Ferramentas do agente (padrão da aula: consultar SKILL.md + correr scripts)
# ---------------------------------------------------------------------------

def ler_skill() -> str:
    """
    Lê e devolve o conteúdo do ficheiro SKILL.md da skill
    'dl163_scie_portas'. Este ficheiro contém as regras de verificação
    de acessibilidade e corta-fogo de portas, a lista de scripts
    disponíveis e as instruções de como os executar e interpretar.

    Deve ser SEMPRE a primeira ferramenta chamada numa conversa, antes
    de executar qualquer script.

    Returns:
        Conteúdo integral do SKILL.md em markdown.
    """
    caminho = os.path.join(PASTA_SKILL, "SKILL.md")
    with open(caminho, "r", encoding="utf-8") as f:
        return f.read()


def executar_script(nome_script: str, argumentos: str = "") -> str:
    """
    Executa um dos scripts Python da skill 'dl163_scie_portas' e devolve
    o seu output (stdout). Os scripts disponíveis e os respectivos
    argumentos estão descritos no SKILL.md (ler primeiro com ler_skill).

    Args:
        nome_script: nome do ficheiro do script, ex.
            "verificar_portas_ifc.py" ou "aplicar_classificacao_ifc.py".
        argumentos: argumentos opcionais separados por espaços, ex.
            "models/SIMPLE_HOUSE.ifc 0.90". String vazia usa os valores
            por omissão do script.

    Returns:
        Output do script (stdout), ou a mensagem de erro (stderr) se a
        execução falhar.
    """
    # Segurança básica: só permitir scripts que existam dentro da pasta da skill
    nome_script = os.path.basename(nome_script)
    caminho_script = os.path.join(PASTA_SCRIPTS, nome_script)
    if not os.path.isfile(caminho_script):
        disponiveis = ", ".join(sorted(os.listdir(PASTA_SCRIPTS)))
        return f"ERRO: script '{nome_script}' não encontrado. Scripts disponíveis: {disponiveis}"

    comando = [sys.executable, caminho_script] + (argumentos.split() if argumentos else [])
    resultado = subprocess.run(
        comando, capture_output=True, text=True, cwd=RAIZ, timeout=120
    )
    if resultado.returncode != 0:
        return f"ERRO na execução do script:\n{resultado.stderr}"
    return resultado.stdout


# ---------------------------------------------------------------------------
# Agente
# ---------------------------------------------------------------------------

agente_conformidade = Agent(
    name="Agente de Conformidade de Portas",
    model=Claude(id="claude-sonnet-4-6"),
    db=SqliteDb(db_file="tmp/agente_conformidade.db"),
    tools=[ler_skill, executar_script],
    instructions=[
        "És um assistente técnico especializado em modelos BIM no formato "
        "IFC, focado em auditar a conformidade de portas (acessibilidade e "
        "classificação corta-fogo).",
        "No início de cada conversa, usa a ferramenta ler_skill para "
        "consultar o SKILL.md — é aí que estão as regras de verificação, os "
        "scripts disponíveis e as instruções de interpretação. Segue essas "
        "instruções à letra.",
        "Nunca respondas a perguntas de conformidade sem antes executar o "
        "script adequado com executar_script e basear a resposta no output "
        "real — nunca inventes larguras nem classificações.",
        "Responde sempre em português europeu, de forma directa e organizada "
        "(podes usar listas ou tabelas em markdown).",
    ],
    markdown=True,
    add_history_to_context=True,
    num_history_runs=5,
)

agent_os = AgentOS(
    id="agente-conformidade-portas",
    description="Agente de auditoria de acessibilidade e corta-fogo em portas IFC",
    agents=[agente_conformidade],
)

app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="agent:app", port=7777, reload=True)
