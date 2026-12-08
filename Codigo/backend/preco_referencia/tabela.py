"""
Consulta às tabelas de referência SIMPRO/Brasíndice — padrões Adapter e Facade.

Adapter: o restante do sistema depende só da interface TabelaReferencia.
Hoje a única implementação é a TabelaDemonstracaoAdapter, que lê a tabela
própria com valores fictícios (as revistas reais são licenciadas). Usar a
tabela real exige apenas um novo adaptador, sem mudar a fachada nem as telas.

Facade: a view chama apenas consultar(). A fachada esconde a fonte, a
montagem da resposta e a cobrança de créditos (ConsultarTabelaReferencia),
que só acontece quando a consulta encontra registros.
"""
from abc import ABC, abstractmethod
from decimal import Decimal

from django.db.models import Q

from creditos.acoes import ConsultarTabelaReferencia
from creditos.carteira import CarteiraCreditos
from preco_referencia.models import RegistroTabelaReferencia

AVISO_DEMONSTRACAO = ('Dados de demonstração: valores fictícios. As revistas SIMPRO e Brasíndice '
                      'são licenciadas e não estão integradas a esta versão.')


class TabelaReferencia(ABC):
    """O que a consulta espera: os registros de referência de um insumo."""

    demonstracao: bool

    @abstractmethod
    def consultar(self, material) -> list[RegistroTabelaReferencia]:
        ...


class TabelaDemonstracaoAdapter(TabelaReferencia):
    """Tabela própria do MedConnect, com valores fictícios."""

    demonstracao = True

    def consultar(self, material) -> list[RegistroTabelaReferencia]:
        filtro = Q()
        if material.cd_tuss:
            filtro |= Q(cd_tuss=material.cd_tuss)
        if material.cd_simpro:
            filtro |= Q(fonte=RegistroTabelaReferencia.FONTE_SIMPRO, codigo_fonte=material.cd_simpro)
        if material.cd_brasindice:
            filtro |= Q(fonte=RegistroTabelaReferencia.FONTE_BRASINDICE, codigo_fonte=material.cd_brasindice)
        if not filtro:
            return []
        return list(
            RegistroTabelaReferencia.objects.filter(filtro, demonstracao=True)
            .order_by('fonte', 'uf', '-vigencia')
        )


class ConsultaTabelaReferenciaFacade:

    def __init__(self, tabela: TabelaReferencia | None = None):
        self._tabela = tabela or TabelaDemonstracaoAdapter()

    def consultar(self, empresa, material) -> dict:
        """
        Lança SaldoInsuficienteError antes de consultar. Sem registros, devolve
        encontrado=False e não cobra.
        """
        carteira = CarteiraCreditos(empresa)
        acao = ConsultarTabelaReferencia(material.ds_mat or material.cd_tuss)
        carteira.garantir_saldo(acao)

        registros = self._tabela.consultar(material)
        if registros:
            carteira.debitar(acao, referencia=f'MAT-{material.cd_mat}')

        resposta = {'encontrado': bool(registros), 'demonstracao': self._tabela.demonstracao}
        if self._tabela.demonstracao:
            resposta['aviso'] = AVISO_DEMONSTRACAO
        resposta['registros'] = [self._como_dict(r) for r in registros]
        return resposta

    def _como_dict(self, registro: RegistroTabelaReferencia) -> dict:
        fonte = registro.get_fonte_display() + (' (demo)' if registro.demonstracao else '')
        return {
            'fonte': fonte,
            'edicao': registro.edicao,
            'cd_tuss': registro.cd_tuss,
            'codigo_fonte': registro.codigo_fonte,
            'descricao': registro.descricao,
            'unidade': registro.unidade,
            'preco': str(Decimal(registro.preco).quantize(Decimal('0.01'))),
            'uf': registro.uf,
            'vigencia': registro.vigencia.isoformat(),
        }
