"""
Carrega a tabela de referência de DEMONSTRAÇÃO (SIMPRO/Brasíndice).

As revistas reais são licenciadas. Esta tabela é própria, com valores
fictícios, e todos os registros ficam marcados como demonstração:

- o registro de exemplo do documento de estimativa de custos (seção 3.3);
- um registro por código TUSS dos insumos cadastrados (Brasíndice para
  medicamentos, SIMPRO para materiais), com preço fictício estável.

É idempotente: rodar de novo atualiza os registros, sem duplicar.

    python manage.py carregar_tabela_referencia_demo
"""
import hashlib
from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from mat_med.models import MatMed
from preco_referencia.models import RegistroTabelaReferencia as Registro

UF = 'SP'
VIGENCIA = date(2026, 10, 1)
EDICAO = {Registro.FONTE_BRASINDICE: '2026-19', Registro.FONTE_SIMPRO: '2026-10'}
PREFIXO = {Registro.FONTE_BRASINDICE: 'BR', Registro.FONTE_SIMPRO: 'SP'}

EXEMPLO_DO_DOCUMENTO = {
    'fonte': Registro.FONTE_BRASINDICE, 'edicao': '2026-19', 'cd_tuss': '99999901',
    'codigo_fonte': 'BR-0001', 'descricao': 'Dipirona sódica 500 mg/mL, ampola 2 mL',
    'unidade': 'Ampola', 'preco': Decimal('1.85'), 'uf': UF, 'vigencia': VIGENCIA,
}


def preco_ficticio(cd_tuss: str) -> Decimal:
    """Entre R$ 0,50 e R$ 120,00, sempre o mesmo para o mesmo código TUSS."""
    numero = int(hashlib.sha256(cd_tuss.encode()).hexdigest()[:8], 16)
    return (Decimal('0.50') + Decimal(numero % 11950) / 100).quantize(Decimal('0.01'))


def registro_do_insumo(insumo: MatMed) -> dict:
    medicamento = (insumo.ds_tipo or '').strip().lower() == 'medicamento'
    fonte = Registro.FONTE_BRASINDICE if medicamento else Registro.FONTE_SIMPRO
    codigo_proprio = insumo.cd_brasindice if medicamento else insumo.cd_simpro
    return {
        'fonte': fonte,
        'edicao': EDICAO[fonte],
        'cd_tuss': insumo.cd_tuss,
        'codigo_fonte': (codigo_proprio or f'{PREFIXO[fonte]}-{insumo.cd_tuss}')[:30],
        'descricao': (insumo.ds_mat or insumo.cd_tuss)[:255],
        'unidade': (insumo.unidade_med or 'Unidade')[:50],
        'preco': preco_ficticio(insumo.cd_tuss),
        'uf': UF,
        'vigencia': VIGENCIA,
    }


class Command(BaseCommand):
    help = 'Carrega a tabela de referência de demonstração (SIMPRO/Brasíndice) com valores fictícios.'

    @transaction.atomic
    def handle(self, *args, **options):
        registros = [EXEMPLO_DO_DOCUMENTO]
        vistos = {EXEMPLO_DO_DOCUMENTO['cd_tuss']}
        for insumo in MatMed.objects.exclude(cd_tuss__isnull=True).exclude(cd_tuss='').order_by('cd_mat'):
            if insumo.cd_tuss not in vistos:
                vistos.add(insumo.cd_tuss)
                registros.append(registro_do_insumo(insumo))

        criados = 0
        for dados in registros:
            chave = {campo: dados[campo] for campo in ('fonte', 'codigo_fonte', 'uf')}
            _, criado = Registro.objects.update_or_create(
                **chave, defaults={**dados, 'demonstracao': True},
            )
            criados += criado

        self.stdout.write(self.style.SUCCESS(
            f'Tabela de demonstração: {len(registros)} registro(s) ({criados} novo(s)). Valores fictícios.'
        ))
