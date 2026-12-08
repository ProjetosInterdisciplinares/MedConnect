from django.db import models


class ItemCatmat(models.Model):
    """
    Cópia local de um item do catálogo de materiais do Governo Federal (CATMAT).

    A API do Compras.gov.br não busca itens por nome, só lista por classe.
    Por isso o catálogo das classes de saúde é carregado para cá
    (python manage.py carregar_catmat) e a busca por nome é feita localmente.
    """
    codigo = models.PositiveIntegerField(primary_key=True, verbose_name='Código CATMAT')
    descricao = models.TextField(verbose_name='Descrição')
    # Descrição normalizada (maiúsculas, sem acentos, "20ML" → "20 ML") usada na busca
    descricao_busca = models.TextField(editable=False)
    codigo_classe = models.PositiveIntegerField(db_index=True)

    class Meta:
        verbose_name = 'Item do catálogo CATMAT'
        verbose_name_plural = 'Itens do catálogo CATMAT'

    def __str__(self):
        return f'{self.codigo} – {self.descricao[:80]}'


class RegistroTabelaReferencia(models.Model):
    """
    Um registro das tabelas de referência de preços (SIMPRO para materiais,
    Brasíndice para medicamentos).

    As revistas reais são licenciadas. Na demonstração, a tabela é própria,
    com valores fictícios e marcada como demonstração
    (python manage.py carregar_tabela_referencia_demo).
    """
    FONTE_SIMPRO = 'SIMPRO'
    FONTE_BRASINDICE = 'BRASINDICE'
    FONTES = [(FONTE_SIMPRO, 'SIMPRO'), (FONTE_BRASINDICE, 'Brasíndice')]

    fonte = models.CharField(max_length=20, choices=FONTES)
    edicao = models.CharField(max_length=20, verbose_name='Edição')
    cd_tuss = models.CharField(max_length=8, db_index=True, verbose_name='Código TUSS')
    codigo_fonte = models.CharField(max_length=30, verbose_name='Código da fonte')
    descricao = models.CharField(max_length=255, verbose_name='Descrição')
    unidade = models.CharField(max_length=50)
    preco = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Preço de referência (R$)')
    uf = models.CharField(max_length=2, verbose_name='UF')
    vigencia = models.DateField(verbose_name='Vigência')
    demonstracao = models.BooleanField(default=True, verbose_name='Dados de demonstração')

    class Meta:
        verbose_name = 'Registro da tabela de referência'
        verbose_name_plural = 'Tabela de referência (SIMPRO/Brasíndice)'
        constraints = [
            models.UniqueConstraint(fields=['fonte', 'codigo_fonte', 'uf'], name='registro_unico_por_fonte_e_uf'),
        ]

    def __str__(self):
        sufixo = ' (demo)' if self.demonstracao else ''
        return f'{self.get_fonte_display()}{sufixo} {self.codigo_fonte} – {self.descricao[:60]}'
