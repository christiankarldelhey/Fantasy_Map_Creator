import api from '@/shared/api/client'
import type { DirectionsResponse } from '../model/types'

export const fetchDirections = (
  startLng: number,
  startLat: number,
  endLng: number,
  endLat: number
) => {
  // Route calculation can take a while, especially before the backend graph
  // cache is warm, so this call overrides the shared client's timeout.
  return api.get<DirectionsResponse>('/directions', {
    timeout: 60000,
    params: {
      start_lng: startLng,
      start_lat: startLat,
      end_lng: endLng,
      end_lat: endLat,
    },
  })
}
