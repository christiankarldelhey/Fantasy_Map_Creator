import { ref } from 'vue'
import axios from 'axios'
import { useUserSettings } from '@/composables/useUserSettings'
import { i18n } from '@/app/i18n'

// Trip/day generation can call an LLM, so it needs a longer timeout than the
// shared client (10s). We use a dedicated instance for this feature.
const tripApi = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
})

tripApi.interceptors.request.use(
  config => {
    const token = localStorage.getItem('me-auth-token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => Promise.reject(error)
)

export interface LatLng {
  lng: number
  lat: number
}

export interface Trip {
  id: string
  name: string | null
  start_lng: number
  start_lat: number
  end_lng: number
  end_lat: number
  transport_mode: string
  start_date: string
  total_distance_km: number | null
  total_time_hours: number | null
  current_day: number
  status: 'active' | 'dead' | 'completed' | null
  end_cause: string | null
  created_at: string
  route: any
  route_completed: any
}

export interface TripDay {
  id: string
  trip_id: string
  day_number: number
  date: string
  start_lng: number
  start_lat: number
  end_lng: number
  end_lat: number
  distance_km: number | null
  walking_hours: number | null
  geometry: unknown
  regions: Array<{ name: string; description_text?: string | null }>
  biomes: string[]
  altitude: string[]
  road_types: Record<string, number>
  locations: Array<{ name: string; type?: string; region?: string; hour?: string; distance_km?: number }>
  climate: unknown
  encounters: Array<{ hour: string; phase: string; region: string; entity: Record<string, unknown> }>
  prompt: string | null
  narrative: string | null
  is_last_day?: boolean
  trip_status?: 'active' | 'dead'
  character_status?: 'alive' | 'dead'
  end_cause?: string | null
  created_at: string
  status?: 'playing' | 'awaiting_choice' | 'ceded' | 'narrated' | 'completed' | null
  live_state?: Record<string, unknown> | null
  places_interaction_id?: number | null
  rest_quality?: number | null
  shadow_effect?: number | null
  // Mind engine wire audit: {request, response} of the episode open/close
  mind_open?: Record<string, unknown> | null
  mind_close?: Record<string, unknown> | null
  // AI generation/sampling metadata actually used for this chapter
  ia_provider?: string | null
  temperature?: number | null
  frequency_penalty?: number | null
  presence_penalty?: number | null
  top_p?: number | null
}

// ---------------------------------------------------------------------------
// The live day (ADR-0023): the day is played in scenes, pausing at forks
// ----------------------------------------------------------------------------
export interface DayScene {
  index: number
  prose: string
  timeRegister: string
  eventIds: string[]
  endsAtFork: boolean
}

export interface ForkOption {
  interactionId: string
  act: string | null
  label: string | null
  skill: string | null
}

export interface PendingFork {
  forkIndex: number
  situationId: string
  encounterIndex: number | null
  options: ForkOption[]
}

export type DayStatus = 'playing' | 'awaiting_choice' | 'ceded' | 'narrated' | 'completed'

export interface DayPublicState {
  status: DayStatus
  scenes: DayScene[]
  chapter: string
  pendingFork: PendingFork | null
  ceded: boolean
  dayNumber: number
  isLastDay: boolean
}

export function useTrips() {
  const trip = ref<Trip | null>(null)
  const days = ref<TripDay[]>([])
  const loading = ref(false)
  const generating = ref(false)
  const error = ref<string | null>(null)
  // True once the server refuses a generation because the user spent their
  // daily quota. Stays true until the next reload — the quota only frees up
  // tomorrow, so there is nothing to re-check within the session.
  const quotaReached = ref(false)
  // The day being played right now (ADR-0023) — null once it completes
  // and joins the rows as a finished chapter.
  const liveDay = ref<DayPublicState | null>(null)
  const { saveUserSettings } = useUserSettings()

  async function createTrip(params: {
    name?: string
    start: LatLng
    end: LatLng
    transport_mode?: string
    start_date?: string
  }): Promise<Trip> {
    loading.value = true
    error.value = null
    try {
      const { data } = await tripApi.post<Trip>('/trips', params)
      trip.value = data
      days.value = []
      // Persist as active trip in user settings
      await saveUserSettings({ active_trip_id: data.id })
      console.log('✅ Created trip and saved as active trip:', data.id)
      return data
    } catch (err) {
      error.value = err instanceof Error ? err.message : i18n.global.t('errors.unknownError')
      console.error('❌ Error creating trip:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  async function generateDay(tripId: string, options: { day_number?: number; seed?: number; language?: string } = {}): Promise<TripDay> {
    generating.value = true
    error.value = null
    try {
      const { data } = await tripApi.post<DayPublicState>(`/trips/${tripId}/days`, options)
      liveDay.value = data
      // The row exists from the moment the day is born — reload so the
      // geometry and the live state both reach the chapter view.
      await getDays(tripId)
      const row = days.value.find((d) => d.day_number === data.dayNumber)
      return (row ?? {}) as TripDay
    } catch (err) {
      const data = axios.isAxiosError(err) ? err.response?.data : null
      if (data?.code === 'daily_quota_reached') {
        quotaReached.value = true
        error.value = i18n.global.t('errors.dailyQuotaReached', { limit: data.limit })
      } else {
        error.value = data?.error
          || (err instanceof Error ? err.message : i18n.global.t('errors.unknownError'))
      }
      console.error('❌ Error generating day:', err)
      throw err
    } finally {
      generating.value = false
    }
  }

  async function getDays(tripId: string): Promise<TripDay[]> {
    loading.value = true
    error.value = null
    try {
      const { data } = await tripApi.get<TripDay[]>(`/trips/${tripId}/days`)
      days.value = data.sort((a, b) => a.day_number - b.day_number)
      return data
    } catch (err) {
      error.value = err instanceof Error ? err.message : i18n.global.t('errors.unknownError')
      console.error('❌ Error loading days:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  async function chooseOption(tripId: string, dayNumber: number, interactionId: string, options: { language?: string } = {}): Promise<DayPublicState> {
    generating.value = true
    error.value = null
    try {
      const { data } = await tripApi.post<DayPublicState>(
        `/trips/${tripId}/days/${dayNumber}/choose`,
        { interaction_id: interactionId, ...options }
      )
      liveDay.value = data.status === 'completed' ? null : data
      if (data.status === 'completed') await getDays(tripId)
      return data
    } catch (err) {
      error.value = err instanceof Error ? err.message : i18n.global.t('errors.unknownError')
      console.error('❌ Error choosing at fork:', err)
      throw err
    } finally {
      generating.value = false
    }
  }

  async function cedeDay(tripId: string, dayNumber: number, options: { language?: string } = {}): Promise<DayPublicState> {
    generating.value = true
    error.value = null
    try {
      const { data } = await tripApi.post<DayPublicState>(
        `/trips/${tripId}/days/${dayNumber}/cede`,
        options
      )
      liveDay.value = data.status === 'completed' ? null : data
      if (data.status === 'completed') await getDays(tripId)
      return data
    } catch (err) {
      error.value = err instanceof Error ? err.message : i18n.global.t('errors.unknownError')
      console.error('❌ Error ceding the day:', err)
      throw err
    } finally {
      generating.value = false
    }
  }

  async function getDayState(tripId: string, dayNumber: number): Promise<DayPublicState | null> {
    try {
      const { data } = await tripApi.get<DayPublicState>(`/trips/${tripId}/days/${dayNumber}/state`)
      liveDay.value = data.status === 'completed' ? null : data
      return data
    } catch (err) {
      console.error('❌ Error loading day state:', err)
      return null
    }
  }

  async function redoNarration(tripId: string, dayNumber: number, options: { language?: string } = {}): Promise<TripDay> {
    generating.value = true
    error.value = null
    try {
      const { data } = await tripApi.post<TripDay>(
        `/trips/${tripId}/days/${dayNumber}/redo-narration`,
        options
      )
      days.value = [...days.value.filter((d) => d.day_number !== data.day_number), data]
        .sort((a, b) => a.day_number - b.day_number)
      return data
    } catch (err) {
      error.value = err instanceof Error ? err.message : i18n.global.t('errors.unknownError')
      console.error('❌ Error redoing narration:', err)
      throw err
    } finally {
      generating.value = false
    }
  }

  async function getSystemPrompt(): Promise<string> {
    try {
      const { data } = await tripApi.get<{ system_prompt: string }>('/trips/meta/system-prompt')
      return data.system_prompt || ''
    } catch (err) {
      console.error('❌ Error loading system prompt:', err)
      return ''
    }
  }

  async function getTrip(tripId: string): Promise<Trip> {
    loading.value = true
    error.value = null
    try {
      const { data } = await tripApi.get<Trip>(`/trips/${tripId}`)
      trip.value = data
      return data
    } catch (err) {
      error.value = err instanceof Error ? err.message : i18n.global.t('errors.unknownError')
      console.error('❌ Error loading trip:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    trip,
    days,
    loading,
    generating,
    error,
    quotaReached,
    liveDay,
    createTrip,
    generateDay,
    chooseOption,
    cedeDay,
    getDayState,
    redoNarration,
    getDays,
    getTrip,
    getSystemPrompt,
  }
}
