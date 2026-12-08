from django.contrib import admin

from preco_referencia.models import ItemCatmat, RegistroTabelaReferencia


@admin.register(ItemCatmat)
class ItemCatmatAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'descricao', 'codigo_classe')
    list_filter = ('codigo_classe',)
    search_fields = ('codigo', 'descricao')


@admin.register(RegistroTabelaReferencia)
class RegistroTabelaReferenciaAdmin(admin.ModelAdmin):
    list_display = ('fonte', 'codigo_fonte', 'cd_tuss', 'descricao', 'unidade', 'preco', 'uf', 'vigencia', 'demonstracao')
    list_filter = ('fonte', 'uf', 'demonstracao')
    search_fields = ('codigo_fonte', 'cd_tuss', 'descricao')
