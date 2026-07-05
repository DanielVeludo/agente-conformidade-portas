"""
verificar_portas_ifc.py
------------------------
Script da skill "dl163_scie_portas".

Lê o modelo IFC e verifica TODAS as IfcDoor em dois critérios:
  1. Acessibilidade  -> OverallWidth >= largura mínima (por omissão 0.77 m)
  2. Corta-fogo      -> existência de Pset_DoorCommon.FireRating, cruzada
                        com Pset_WallCommon.IsExternal da parede hospedeira

Uso (a partir da raiz do projecto):
    python skills/dl163_scie_portas/scripts/verificar_portas_ifc.py [caminho_ifc] [largura_minima_m]

Ambos os argumentos são opcionais:
    caminho_ifc       -> por omissão: models/SIMPLE_HOUSE.ifc
    largura_minima_m  -> por omissão: 0.77

O resultado é impresso no stdout em texto simples, para que o agente de IA
possa capturá-lo e interpretá-lo.
"""

import os
import sys

import ifcopenshell
import ifcopenshell.util.element as Element

# Raiz do projecto = 3 níveis acima deste script (scripts/ -> dl163_scie_portas/ -> skills/ -> raiz)
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MODELO_DEFEITO = os.path.join(RAIZ, "models", "SIMPLE_HOUSE.ifc")

LARGURA_MINIMA_DEFEITO = 0.77          # m — valor indicativo DL 163/2006
CLASSIFICACAO_RECOMENDADA = "EI 30"    # valor ilustrativo para portas interiores
TOLERANCIA_M = 0.001                   # 1 mm, para absorver erros de vírgula flutuante do IFC


def parede_hospedeira(porta):
    """IfcWall que aloja a porta, via IfcRelFillsElement -> IfcRelVoidsElement."""
    fills = porta.FillsVoids
    if not fills:
        return None
    opening = fills[0].RelatingOpeningElement
    voids = opening.VoidsElements if opening else None
    if not voids:
        return None
    return voids[0].RelatingBuildingElement


def is_external(parede):
    """True/False/None consoante Pset_WallCommon.IsExternal exista na parede."""
    if parede is None:
        return None
    psets = Element.get_psets(parede)
    return psets.get("Pset_WallCommon", {}).get("IsExternal")


def main():
    caminho = sys.argv[1] if len(sys.argv) > 1 else MODELO_DEFEITO
    largura_min = float(sys.argv[2]) if len(sys.argv) > 2 else LARGURA_MINIMA_DEFEITO

    model = ifcopenshell.open(caminho)
    portas = model.by_type("IfcDoor")

    print(f"MODELO: {os.path.basename(caminho)}")
    print(f"PORTAS ENCONTRADAS: {len(portas)}")
    print(f"LARGURA MINIMA USADA: {largura_min:.2f} m")
    print("-" * 70)

    resumo = {
        "acessiveis": 0,
        "nao_acessiveis": 0,
        "sem_largura": 0,
        "fogo_ok": 0,
        "fogo_nao_aplicavel": 0,
        "fogo_por_classificar": 0,
        "fogo_dados_insuficientes": 0,
        "criticas": 0,
    }

    for porta in portas:
        # --- Critério 1: acessibilidade ---
        largura = porta.OverallWidth
        if largura is None:
            acess_txt = "largura NAO DEFINIDA no IFC -> nao avaliavel"
            acessivel = False
            resumo["sem_largura"] += 1
        else:
            acessivel = largura >= (largura_min - TOLERANCIA_M)
            acess_txt = f"largura {largura:.2f} m -> {'CONFORME' if acessivel else 'NAO CONFORME'}"
            resumo["acessiveis" if acessivel else "nao_acessiveis"] += 1

        # --- Critério 2: corta-fogo ---
        psets = Element.get_psets(porta)
        fire_rating = psets.get("Pset_DoorCommon", {}).get("FireRating")
        externa = is_external(parede_hospedeira(porta))

        if fire_rating:
            fogo_txt = f"classificacao existente = {fire_rating}"
            fogo_pendente = False
            resumo["fogo_ok"] += 1
        elif externa is True:
            fogo_txt = "porta EXTERIOR -> classificacao corta-fogo nao aplicavel"
            fogo_pendente = False
            resumo["fogo_nao_aplicavel"] += 1
        elif externa is False:
            fogo_txt = f"porta INTERIOR SEM classificacao -> recomenda-se {CLASSIFICACAO_RECOMENDADA}"
            fogo_pendente = True
            resumo["fogo_por_classificar"] += 1
        else:
            fogo_txt = "parede hospedeira sem Pset_WallCommon.IsExternal -> dados insuficientes"
            fogo_pendente = True
            resumo["fogo_dados_insuficientes"] += 1

        critica = (not acessivel) and fogo_pendente and externa is False
        if critica:
            resumo["criticas"] += 1

        print(f"PORTA {porta.GlobalId} ({porta.Name})")
        print(f"  Acessibilidade : {acess_txt}")
        print(f"  Corta-fogo     : {fogo_txt}")
        if critica:
            print("  >>> PORTA CRITICA: falha simultanea nos dois criterios <<<")

    print("-" * 70)
    print("RESUMO:")
    print(f"  Acessibilidade -> conformes: {resumo['acessiveis']} | nao conformes: {resumo['nao_acessiveis']} | sem largura: {resumo['sem_largura']}")
    print(f"  Corta-fogo     -> classificadas: {resumo['fogo_ok']} | nao aplicavel (ext.): {resumo['fogo_nao_aplicavel']} | por classificar: {resumo['fogo_por_classificar']} | dados insuficientes: {resumo['fogo_dados_insuficientes']}")
    print(f"  Portas criticas: {resumo['criticas']}")


if __name__ == "__main__":
    main()
