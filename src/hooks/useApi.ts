import { useState, useCallback } from 'react'
import type { LoadingState } from '../types'

interface UseApiOptions<T> {
  onSuccess?: (data: T) => void
  onError?: (error: Error) => void
}

export function useApi<T, P = unknown>(
  apiFunction: (params: P) => Promise<T>,
  options?: UseApiOptions<T>
) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<Error | null>(null)
  const [status, setStatus] = useState<LoadingState>('idle')

  const execute = useCallback(
    async (params: P) => {
      try {
        setStatus('loading')
        setError(null)
        const result = await apiFunction(params)
        setData(result)
        setStatus('success')
        options?.onSuccess?.(result)
        return result
      } catch (err) {
        const error = err instanceof Error ? err : new Error('An error occurred')
        setError(error)
        setStatus('error')
        options?.onError?.(error)
        throw error
      }
    },
    [apiFunction, options]
  )

  const reset = useCallback(() => {
    setData(null)
    setError(null)
    setStatus('idle')
  }, [])

  return {
    data,
    error,
    status,
    isLoading: status === 'loading',
    isSuccess: status === 'success',
    isError: status === 'error',
    isIdle: status === 'idle',
    execute,
    reset,
  }
}
