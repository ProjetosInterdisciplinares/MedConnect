"""Testes da sugestão de CATMAT e da consulta à tabela de referência SIMPRO/Brasíndice (demonstração)."""
from datetime import date
from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from creditos.acoes import ConsultarTabelaReferencia
from creditos.carteira import CarteiraCreditos, SaldoInsuficienteError
from creditos.models import PacoteCredito, TransacaoCredito
from mat_med.models import MatMed
from pessoa_juridica.models import PessoaJuridica
from preco_referencia.busca import normalizar, sugerir_catmat
from preco_referencia.models import ItemCatmat, RegistroTabelaReferencia as Registro
from preco_referencia.tabela import ConsultaTabelaReferenciaFacade, TabelaReferencia

CUSTO = ConsultarTabelaReferencia.CUSTO


def item(codigo, descricao, classe=6515):
    return ItemCatmat.objects.create(codigo=codigo, descricao=descricao, descricao_busca=normalizar(descricao),
                                     codigo_classe=classe)


def criar_empresa(cnpj='33333333000133', creditos=0):
    empresa = PessoaJuridica.objects.create(
        nm_pessoaj='H', email_pj=f'{cnpj}@t.com', senha_pj='x', resp_tec='R',
        nr_cnpj=cnpj, razao_social='H LTDA', status='ATIVA',
    )
    if creditos:
        pacote = PacoteCredito.objects.create(nome=f'P{cnpj}', quantidade_creditos=creditos, preco=1)
        CarteiraCreditos(empresa).comprar_pacote(pacote, 'PIX')
    return empresa


def registro(cd_tuss='99999901', fonte=Registro.FONTE_BRASINDICE, codigo_fonte='BR-0001', **extra):
    dados = {'edicao': '2026-19', 'descricao': 'Dipirona sódica 500 mg/mL, ampola 2 mL', 'unidade': 'Ampola',
             'preco': Decimal('1.85'), 'uf': 'SP', 'vigencia': date(2026, 10, 1)}
    dados.update(extra)
    return Registro.objects.create(fonte=fonte, cd_tuss=cd_tuss, codigo_fonte=codigo_fonte, **dados)


class NormalizacaoTests(TestCase):
    def test_separa_numero_da_unidade_e_remove_acentos(self):
        self.assertEqual(normalizar('Seringa 20ml'), ' SERINGA 20 ML ')
        self.assertEqual(normalizar('SERINGA, CAPACIDADE: 20 ML'), ' SERINGA CAPACIDADE 20 ML ')
        self.assertEqual(normalizar('Solução 0,9%'), ' SOLUCAO 0.9 ')


class SugestaoCatmatTests(TestCase):
    def setUp(self):
        item(1, 'SERINGA, MATERIAL: POLIPROPILENO, CAPACIDADE: 20 ML, BICO: LUER LOCK')
        item(2, 'SERINGA, MATERIAL: POLIPROPILENO, CAPACIDADE: 120 ML')
        item(3, 'AGULHA, APLICAÇÃO: P/ SERINGA, DIMENSÃO: 25 X 7')
        item(4, 'DIPIRONA SÓDICA, DOSAGEM: 500 MG/ML, FORMA: SOLUÇÃO INJETÁVEL', classe=6505)

    def test_acha_pelo_nome_e_pela_capacidade(self):
        self.assertEqual([i.codigo for i in sugerir_catmat('seringa 20ml')], [1])

    def test_numero_casa_inteiro(self):
        self.assertNotIn(2, [i.codigo for i in sugerir_catmat('seringa 20 ml')])

    def test_quem_comeca_com_o_termo_vem_primeiro(self):
        # Seringas primeiro (a mais curta antes); a agulha "p/ seringa" por último
        self.assertEqual([i.codigo for i in sugerir_catmat('seringa')], [2, 1, 3])

    def test_filtra_pela_categoria(self):
        self.assertEqual([i.codigo for i in sugerir_catmat('dipirona', 'Medicamento')], [4])
        self.assertEqual(sugerir_catmat('dipirona', 'Material Hospitalar'), [])

    def test_termo_curto_nao_busca(self):
        self.assertEqual(sugerir_catmat('se'), [])

    def test_rota_de_sugestoes(self):
        api = APIClient()
        api.force_authenticate(user=criar_empresa())
        resposta = api.get('/api/medconnect/catmat/sugestoes/', {'q': 'seringa 20ml'}).json()
        self.assertEqual(resposta[0]['codigo'], '1')


class TabelaFalsa(TabelaReferencia):
    """Dublê da fonte: conta as chamadas."""
    demonstracao = True

    def __init__(self, registros=None):
        self.registros = registros or []
        self.chamadas = 0

    def consultar(self, material):
        self.chamadas += 1
        return self.registros


class ConsultaTabelaReferenciaTests(TestCase):
    URL = '/api/medconnect/tabela-referencia/'

    def setUp(self):
        self.empresa = criar_empresa(creditos=CUSTO + 5)
        self.material = MatMed.objects.create(ds_mat='Dipirona', ds_tipo='Medicamento', cd_tuss='99999901',
                                              ds_pessoaj=self.empresa)
        self.api = APIClient()
        self.api.force_authenticate(user=self.empresa)

    def saldo(self, empresa=None):
        return CarteiraCreditos(empresa or self.empresa).saldo()

    def test_encontra_pelo_tuss_marca_como_demonstracao_e_cobra(self):
        registro()

        resp = self.api.post(self.URL, {'cd_mat': self.material.cd_mat}, format='json')

        self.assertEqual(resp.status_code, 200, resp.content)
        corpo = resp.json()
        self.assertTrue(corpo['encontrado'])
        self.assertTrue(corpo['demonstracao'])
        self.assertIn('fictícios', corpo['aviso'])
        self.assertEqual(corpo['registros'], [{
            'fonte': 'Brasíndice (demo)', 'edicao': '2026-19', 'cd_tuss': '99999901', 'codigo_fonte': 'BR-0001',
            'descricao': 'Dipirona sódica 500 mg/mL, ampola 2 mL', 'unidade': 'Ampola', 'preco': '1.85',
            'uf': 'SP', 'vigencia': '2026-10-01',
        }])
        self.assertEqual(self.saldo(), 5)
        debito = TransacaoCredito.objects.get(pessoa_juridica=self.empresa, tipo='D')
        self.assertEqual((debito.quantidade, debito.funcionalidade), (CUSTO, 'TABELA_REFERENCIA'))

    def test_encontra_pelo_codigo_simpro_do_insumo(self):
        self.material.cd_tuss = '11111111'
        self.material.cd_simpro = 'SP-777'
        self.material.save()
        registro(cd_tuss='22222222', fonte=Registro.FONTE_SIMPRO, codigo_fonte='SP-777')

        resp = self.api.post(self.URL, {'cd_mat': self.material.cd_mat}, format='json')

        self.assertEqual(resp.json()['registros'][0]['fonte'], 'SIMPRO (demo)')

    def test_sem_registro_nao_cobra(self):
        resp = self.api.post(self.URL, {'cd_mat': self.material.cd_mat}, format='json')

        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.json()['encontrado'])
        self.assertEqual(resp.json()['registros'], [])
        self.assertEqual(self.saldo(), CUSTO + 5)

    def test_sem_saldo_retorna_402_e_nao_consulta(self):
        pobre = criar_empresa('44444444000144', creditos=CUSTO - 1)
        tabela = TabelaFalsa([registro()])

        with self.assertRaises(SaldoInsuficienteError):
            ConsultaTabelaReferenciaFacade(tabela).consultar(pobre, self.material)
        self.assertEqual(tabela.chamadas, 0)

        self.api.force_authenticate(user=pobre)
        resp = self.api.post(self.URL, {'cd_mat': self.material.cd_mat}, format='json')
        self.assertEqual(resp.status_code, 402)
        self.assertTrue(resp.json()['saldo_insuficiente'])

    def test_comprador_tambem_pode_consultar(self):
        registro()
        comprador = criar_empresa('55555555000155', creditos=CUSTO)
        self.api.force_authenticate(user=comprador)

        resp = self.api.post(self.URL, {'cd_mat': self.material.cd_mat}, format='json')

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.saldo(comprador), 0)

    def test_insumo_obrigatorio_e_existente(self):
        self.assertEqual(self.api.post(self.URL, {}, format='json').status_code, 400)
        self.assertEqual(self.api.post(self.URL, {'cd_mat': 999999}, format='json').status_code, 404)

    def test_rota_antiga_do_catmat_foi_removida(self):
        resp = self.api.post('/api/medconnect/preco-referencia/', {'cd_mat': self.material.cd_mat}, format='json')
        self.assertEqual(resp.status_code, 404)


class CarregarTabelaDemoTests(TestCase):
    def setUp(self):
        empresa = criar_empresa()
        MatMed.objects.create(ds_mat='Ceftriaxona 1 g', ds_tipo='Medicamento', unidade_med='Frasco-ampola',
                              cd_tuss='90000001', ds_pessoaj=empresa)
        MatMed.objects.create(ds_mat='Luva de látex M', ds_tipo='Material Hospitalar', unidade_med='Caixa',
                              cd_tuss='79000005', ds_pessoaj=empresa)

    def carregar(self):
        call_command('carregar_tabela_referencia_demo', stdout=StringIO())

    def test_carrega_exemplo_do_documento_e_um_registro_por_insumo(self):
        self.carregar()

        exemplo = Registro.objects.get(codigo_fonte='BR-0001')
        self.assertEqual((exemplo.cd_tuss, exemplo.preco, exemplo.uf), ('99999901', Decimal('1.85'), 'SP'))
        self.assertEqual(Registro.objects.get(cd_tuss='90000001').fonte, Registro.FONTE_BRASINDICE)
        self.assertEqual(Registro.objects.get(cd_tuss='79000005').fonte, Registro.FONTE_SIMPRO)
        self.assertFalse(Registro.objects.filter(demonstracao=False).exists())

    def test_rodar_de_novo_nao_duplica_e_mantem_o_preco(self):
        self.carregar()
        preco = Registro.objects.get(cd_tuss='90000001').preco
        self.carregar()

        self.assertEqual(Registro.objects.count(), 3)
        self.assertEqual(Registro.objects.get(cd_tuss='90000001').preco, preco)
