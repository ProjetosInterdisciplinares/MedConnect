"use client"

import { ConsultaTabelaReferencia } from "@/types"
import { buildUrl, getAuthHeaders, handleResponse, ServiceResult } from "@/server/middleware"

/** Consulta às tabelas de referência SIMPRO/Brasíndice (na demonstração, valores fictícios). */
export default async function servicesPostTabelaReferencia(cdMat: number): Promise<ServiceResult<ConsultaTabelaReferencia>> {
  const response = await fetch(buildUrl("/api/medconnect/tabela-referencia/"), {
    method: "POST",
    headers: getAuthHeaders(),
    body: JSON.stringify({ cd_mat: cdMat }),
  })
  return handleResponse<ConsultaTabelaReferencia>(response, "Não foi possível consultar a tabela de referência")
}
