export interface MatMed {
  cd_mat: number
  ds_mat?: string

  ds_marca?: string
  ds_tipo?: string
  ds_pessoaj: number

  unidade_med?: string
  cd_tuss: string
  cd_simpro?: string | null
  cd_brasindice?: string | null
  cd_catmat?: string | null
}

export interface CreateMatMedForm {
  ds_mat?: string

  ds_marca?: string
  ds_tipo?: string
  ds_pessoaj: number

  unidade_med?: string
  cd_tuss: string
  cd_simpro?: string
  cd_brasindice?: string
  cd_catmat?: string
}

export interface SugestaoCatmat {
  codigo: string
  descricao: string
}

/** Um registro das tabelas SIMPRO/Brasíndice (na demonstração, valores fictícios). */
export interface RegistroTabelaReferencia {
  fonte: string
  edicao: string
  cd_tuss: string
  codigo_fonte: string
  descricao: string
  unidade: string
  preco: string
  uf: string
  vigencia: string
}

export interface ConsultaTabelaReferencia {
  encontrado: boolean
  demonstracao: boolean
  aviso?: string
  registros: RegistroTabelaReferencia[]
}

export type UpdateMatMedForm = Partial<CreateMatMedForm>
