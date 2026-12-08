"""
Ações pagas com créditos — padrão Decorator.

AcaoPaga é o componente. PublicarAnuncio, GerarDescricaoIA, AnalisarEstoqueIA,
RecomendarAnunciosIA, ConsultarTabelaReferencia e ImportarPlanilha são os
componentes concretos, com custo fixo. DecoradorAcao envolve outra ação e
repassa custo e descrição; os decoradores concretos acrescentam comportamento
(PublicacaoEmLote multiplica o custo pela quantidade).

Nova funcionalidade paga → nova classe concreta.
Novo adicional sobre uma ação existente → novo decorador.
Em nenhum dos casos as classes existentes mudam.

Custos conforme a tabela de créditos do documento de estimativa de custos
(1 crédito = R$ 0,25).
"""
from abc import ABC, abstractmethod


class AcaoPaga(ABC):

    @property
    @abstractmethod
    def codigo(self) -> str:
        """Identificador gravado no extrato (TransacaoCredito.funcionalidade)."""

    @abstractmethod
    def custo(self) -> int:
        ...

    @abstractmethod
    def descricao(self) -> str:
        ...


class AcaoComCustoFixo(AcaoPaga):
    """Base dos componentes concretos: código e custo vêm de constantes da classe."""
    CODIGO: str
    CUSTO: int
    DESCRICAO: str

    def __init__(self, detalhe: str | None = None):
        self._detalhe = detalhe

    @property
    def codigo(self) -> str:
        return self.CODIGO

    def custo(self) -> int:
        return self.CUSTO

    def descricao(self) -> str:
        return f'{self.DESCRICAO} ({self._detalhe})' if self._detalhe else self.DESCRICAO


class PublicarAnuncio(AcaoComCustoFixo):
    CODIGO = 'PUBLICAR_ANUNCIO'
    CUSTO = 10
    DESCRICAO = 'Publicação de novo anúncio no catálogo'


class GerarDescricaoIA(AcaoComCustoFixo):
    """Cobrada a cada geração de descrição, quando a IA responde."""
    CODIGO = 'IA_DESCRICAO'
    CUSTO = 3
    DESCRICAO = 'Geração de descrição com IA'


class RecomendarAnunciosIA(AcaoComCustoFixo):
    """Recomendação de anúncios pela IA, com base nos interesses de busca da empresa."""
    CODIGO = 'IA_RECOMENDACAO'
    CUSTO = 12
    DESCRICAO = 'Recomendação inteligente de anúncios por IA'


class ConsultarTabelaReferencia(AcaoComCustoFixo):
    """Consulta às tabelas de referência SIMPRO/Brasíndice (na demonstração, dados fictícios)."""
    CODIGO = 'TABELA_REFERENCIA'
    CUSTO = 60
    DESCRICAO = 'Consulta à tabela de referência SIMPRO/Brasíndice'


class ImportarPlanilha(AcaoComCustoFixo):
    """Importação em massa de anúncios por planilha: custo fixo por planilha."""
    CODIGO = 'IMPORTACAO_PLANILHA'
    CUSTO = 60
    DESCRICAO = 'Importação em massa de anúncios por planilha'


class AnalisarEstoqueIA(AcaoComCustoFixo):
    """Análise da planilha de movimentação de estoque com IA (sugestão do que anunciar)."""
    CODIGO = 'IA_ANALISE_ESTOQUE'
    CUSTO = 3
    DESCRICAO = 'Análise de estoque com IA'


class DecoradorAcao(AcaoPaga):
    """Decorador base: guarda a ação envolvida e delega tudo a ela."""

    def __init__(self, acao: AcaoPaga):
        self._acao = acao

    @property
    def codigo(self) -> str:
        return self._acao.codigo

    def custo(self) -> int:
        return self._acao.custo()

    def descricao(self) -> str:
        return self._acao.descricao()


class PublicacaoEmLote(DecoradorAcao):
    """Aplica a ação envolvida a vários itens de uma vez."""

    def __init__(self, acao: AcaoPaga, quantidade: int):
        super().__init__(acao)
        if quantidade <= 0:
            raise ValueError('A quantidade do lote deve ser positiva.')
        self._quantidade = quantidade

    def custo(self) -> int:
        return self._acao.custo() * self._quantidade

    def descricao(self) -> str:
        return f'{self._acao.descricao()} (em massa: {self._quantidade} anúncios)'


# Ações exibidas na tabela de custos (GET /creditos/custos/)
ACOES_COM_CUSTO = (
    PublicarAnuncio, GerarDescricaoIA, RecomendarAnunciosIA,
    ConsultarTabelaReferencia, ImportarPlanilha, AnalisarEstoqueIA,
)


def tabela_de_custos() -> list[dict]:
    return [
        {'codigo': acao.CODIGO, 'descricao': acao.DESCRICAO, 'custo': acao.CUSTO}
        for acao in ACOES_COM_CUSTO
    ]
