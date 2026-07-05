"""
aplicar_classificacao_ifc.py
-----------------------------
Script da skill "dl163_scie_portas".

Escreve de volta no modelo IFC os resultados da verificação:
  - Pset_DoorCommon.FireRating (EI 30 por omissão) nas portas interiores
    sem classificação;
  - Pset customizado "Pset_ComplianceCheck" em TODAS as portas, com:
        AcessibilidadeConforme      (bool)
        ClassificacaoFogoDefinida   (bool)
        ClassificacaoFogoAplicavel  (bool)
        EstadoGeral                 ("Conforme" / "Nao conforme" / "Critico")
        DataVerificacao             (ISO yyyy-mm-dd)

O ficheiro original NUNCA é sobrescrito: é gravada uma cópia nova com o
sufixo "_verificado".

Uso (a partir da raiz do projecto):
    python skills/dl163_scie_portas/scripts/aplicar_classificacao_ifc.py [caminho_ifc] [largura_minima_m]
"""

import datetime
import os
import sys

import ifcopenshell
import ifcopenshell.api.pset
import ifcopenshell.util.element as Element

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MODELO_DEFEITO = os.path.join(RAIZ, "models", "SIMPLE_HOUSE.ifc")

LARGURA_MINIMA_DEFEITO = 0.77
CLASSIFICACAO_RECOMENDADA = "EI 30"
TOLERANCIA_M = 0.001  # 1 mm


def parede_hospedeira(porta):
    fills = porta.FillsVoids
    if not fills:
        return None
    opening = fills[0].RelatingOpeningElement
    voids = opening.VoidsElements if opening else None
    if not voids:
        return None
    return voids[0].RelatingBuildingElement


def is_external(parede):
    if parede is None:
        return None
    psets = Element.get_psets(parede)
    return psets.get("Pset_WallCommon", {}).get("IsExternal")


def main():
    caminho = sys.argv[1] if len(sys.argv) > 1 else MODELO_DEFEITO
    largura_min = float(sys.argv[2]) if len(sys.argv) > 2 else LARGURA_MINIMA_DEFEITO

    model = ifcopenshell.open(caminho)
    portas = model.by_type("IfcDoor")
    hoje = datetime.date.today().isoformat()

    n_fogo_atribuido = 0
    for porta in portas:
        largura = porta.OverallWidth
        acessivel = largura is not None and largura >= (largura_min - TOLERANCIA_M)

        psets = Element.get_psets(porta)
        fire_rating = psets.get("Pset_DoorCommon", {}).get("FireRating")
        externa = is_external(parede_hospedeira(porta))

        # Atribuir classificação recomendada às portas interiores sem FireRating
        if not fire_rating and externa is False:
            pset_fogo = ifcopenshell.api.pset.add_pset(model, product=porta, name="Pset_DoorCommon")
            ifcopenshell.api.pset.edit_pset(
                model, pset=pset_fogo, properties={"FireRating": CLASSIFICACAO_RECOMENDADA}
            )
            fire_rating = CLASSIFICACAO_RECOMENDADA
            n_fogo_atribuido += 1

        # "Conforme" ao nível do fogo = tem classificação OU não é aplicável (exterior)
        fogo_conforme = bool(fire_rating) or externa is True

        estado = "Conforme"
        if not acessivel and not fogo_conforme:
            estado = "Critico"
        elif not acessivel or not fogo_conforme:
            estado = "Nao conforme"

        pset_check = ifcopenshell.api.pset.add_pset(model, product=porta, name="Pset_ComplianceCheck")
        ifcopenshell.api.pset.edit_pset(
            model,
            pset=pset_check,
            properties={
                "AcessibilidadeConforme": bool(acessivel),
                "ClassificacaoFogoDefinida": bool(fire_rating),
                "ClassificacaoFogoAplicavel": externa is not True,
                "EstadoGeral": estado,
                "DataVerificacao": hoje,
            },
        )

    base, ext = os.path.splitext(caminho)
    caminho_saida = f"{base}_verificado{ext}"
    model.write(caminho_saida)

    print(f"PORTAS PROCESSADAS: {len(portas)}")
    print(f"CLASSIFICACOES {CLASSIFICACAO_RECOMENDADA} ATRIBUIDAS: {n_fogo_atribuido}")
    print(f"FICHEIRO GRAVADO: {caminho_saida}")
    print("NOTA: o ficheiro original nao foi alterado.")


if __name__ == "__main__":
    main()
