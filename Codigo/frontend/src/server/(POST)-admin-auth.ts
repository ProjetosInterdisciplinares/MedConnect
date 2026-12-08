"use client"

import { AdminLoginRequest, AuthLoginResponse } from "@/types"

/** Acesso administrativo: entra com o e-mail da conta admin, não com CNPJ. */
export default async function servicesAdminAuth({
  email,
  password
}: AdminLoginRequest): Promise<
  AuthLoginResponse |
  { isError: true; status: number; message: string }
> {
  const baseURL = process.env.NEXT_PUBLIC_API_URL

  if (!baseURL) {
    throw new Error("NEXT_PUBLIC_API_URL não está definida")
  }

  const response = await fetch(
    `${baseURL}/authentication/login/admin`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ email: email.trim(), password })
    }
  )

  const data = await response.json()

  if (!response.ok) {
    return {
      isError: true,
      status: response.status,
      message: data?.error || "Não foi possível autenticar"
    }
  }

  return data as AuthLoginResponse
}
