import { request } from '@/utils/request'
import type { ApiResponse } from '@/types/api'
import type { AuthUser, LoginPayload, LoginResult } from '@/types/auth'

export function loginApi(payload: LoginPayload) {
  return request.post<ApiResponse<LoginResult>>('/auth/login', payload)
}

export function getCurrentUserApi() {
  return request.get<ApiResponse<AuthUser>>('/auth/me')
}
