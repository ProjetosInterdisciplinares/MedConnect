"use client"

import { buildUrl, getAuthHeaders, handleResponse, ServiceResult } from "@/server/middleware"

export interface RecomendacaoIA {
  /** Anúncios recomendados, do mais ao menos recomendado. */
  anuncios: number[]
}

/** Recomendação inteligente de anúncios por IA (paga; só cobra quando há recomendações). */
export default async function servicesPostRecomendacoes(): Promise<ServiceResult<RecomendacaoIA>> {
  const response = await fetch(buildUrl("/api/medconnect/recomendacoes/"), {
    method: "POST",
    headers: getAuthHeaders(),
  })
  return handleResponse<RecomendacaoIA>(response, "Não foi possível gerar as recomendações")
}
