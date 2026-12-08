"""Testes dos parsers de prospecção. Nenhum teste acessa a rede."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import comum  # noqa: E402
from enriquecer_cnpj import normalizar_resposta  # noqa: E402
from importar_aneel import processar  # noqa: E402


class ComumTest(unittest.TestCase):
    def test_normalizar_e_formatar_cnpj(self) -> None:
        self.assertEqual(comum.normalizar_cnpj("33.000.167/0001-01"), "33000167000101")
        self.assertEqual(comum.formatar_cnpj("33000167000101"), "33.000.167/0001-01")

    def test_cnpj_valido(self) -> None:
        self.assertTrue(comum.cnpj_valido("33.000.167/0001-01"))
        self.assertFalse(comum.cnpj_valido("33.000.167/0001-02"))
        self.assertFalse(comum.cnpj_valido("00.000.000/0001-00"))
        self.assertFalse(comum.cnpj_valido(""))

    def test_extrair_cnpj(self) -> None:
        self.assertEqual(
            comum.extrair_cnpj("Titular: SOLAR X LTDA, CNPJ 33.000.167/0001-01, Curitiba"),
            "33.000.167/0001-01",
        )
        self.assertIsNone(comum.extrair_cnpj("sem documento"))

    def test_cnae_elegivel(self) -> None:
        self.assertTrue(comum.cnae_elegivel("3511-5/01"))
        self.assertTrue(comum.cnae_elegivel("4321500"))
        self.assertTrue(comum.cnae_elegivel("0111301", ["3513-1/00"]))
        self.assertFalse(comum.cnae_elegivel("0111-3/01"))

    def test_detectar_coluna(self) -> None:
        cabecalho = ["Empreendimento", "Município", "UF", "Potência (kW)"]
        self.assertEqual(comum.detectar_coluna(cabecalho, ["nome", "empreendimento"]), "Empreendimento")
        self.assertEqual(comum.detectar_coluna(cabecalho, ["uf"]), "UF")
        self.assertIsNone(comum.detectar_coluna(cabecalho, ["cnpj"]))

    def test_slug(self) -> None:
        self.assertEqual(comum.slug("Solar Paraná Energia Ltda."), "solar-parana-energia-ltda")


class NormalizarRespostaTest(unittest.TestCase):
    def test_extrai_campos_e_ignora_socios(self) -> None:
        payload = {
            "razao_social": "SOLAR PARANA LTDA",
            "nome_fantasia": "Solar Paraná",
            "municipio": "Curitiba",
            "uf": "pr",
            "cnae_fiscal": 3511501,
            "cnae_fiscal_descricao": "Geração de energia elétrica",
            "cnaes_secundarios": [{"codigo": 4321500, "descricao": "Instalação elétrica"}],
            "porte": "DEMAIS",
            "capital_social": 100000.0,
            "descricao_situacao_cadastral": "ATIVA",
            "data_inicio_atividade": "2020-01-01",
            "ddd_telefone_1": "41",
            "telefone_1": "900000000",
            "email": "CONTATO@EXEMPLO.COM",
            "qsa": [{"nome_socio": "Fulano de Tal", "cnpj_cpf_do_socio": "***"}],
        }
        resultado = normalizar_resposta(payload)
        self.assertEqual(resultado["razao_social"], "SOLAR PARANA LTDA")
        self.assertEqual(resultado["uf"], "PR")
        self.assertEqual(resultado["cnae_principal"], "3511501")
        self.assertEqual(resultado["cnae_secundarios"], "4321500")
        self.assertEqual(resultado["email_publico"], "contato@exemplo.com")
        self.assertEqual(resultado["elegivel"], "sim")
        self.assertNotIn("qsa", resultado)
        self.assertNotIn("Fulano", str(resultado))

    def test_fora_do_parana_nao_e_elegivel(self) -> None:
        payload = {
            "razao_social": "SOLAR SP LTDA",
            "uf": "SP",
            "cnae_fiscal": 3511501,
            "cnaes_secundarios": [],
        }
        self.assertEqual(normalizar_resposta(payload)["elegivel"], "nao")


class ImportarAneelTest(unittest.TestCase):
    def test_filtra_uf_e_deduplica_pela_maior_potencia(self) -> None:
        conteudo = (
            "Empreendimento;Municipio;UF;Potencia (kW);Titular\n"
            "Usina A;Curitiba;PR;100;Solar A Ltda 33.000.167/0001-01\n"
            "Usina A;Curitiba;PR;150;Solar A Ltda 33.000.167/0001-01\n"
            "Usina B;Londrina;PR;80;Sem documento\n"
            "Usina C;Campinas;SP;200;Solar C Ltda\n"
        )
        with tempfile.TemporaryDirectory() as pasta:
            entrada = Path(pasta) / "aneel.csv"
            entrada.write_text(conteudo, encoding="utf-8-sig")
            registros = processar(entrada, uf_alvo="PR")

        self.assertEqual(len(registros), 2)
        usina_a = next(registro for registro in registros if registro["nome"] == "Usina A")
        self.assertEqual(usina_a["cnpj"], "33.000.167/0001-01")
        self.assertEqual(usina_a["potencia_kw"], "150.00")
        usina_b = next(registro for registro in registros if registro["nome"] == "Usina B")
        self.assertEqual(usina_b["cnpj"], "")
        self.assertEqual(usina_b["observacao"], "CNPJ não encontrado na exportação")


if __name__ == "__main__":
    unittest.main()
