import { ref, watch } from 'vue'
import api from '@/shared/api/client'
import { useUserSettings } from '@/entities/user/model/useUserSettings'
import { i18n } from '@/app/i18n'

const TOKEN_KEY = 'me-auth-token'

export interface CharacterState {
  id: number
  name: string
  current_lng: number
  current_lat: number
  type: string
  gender: string
  active: boolean
  description: string
  description_es?: string | null
  resistance: number
  energy: number
  shadow: number
  permadeath: boolean
  status: 'alive' | 'dead'
  updated_at: string
  current_location: string | null
  current_region: string | null
  coins?: number
  days_without_food?: number
  days_without_water?: number
  template_id?: number
  skill_tracking?: number
  skill_persuasion?: number
  skill_ranged?: number
  skill_melee?: number
  skill_lore?: number
  skill_stealth?: number
  skill_endurance?: number
  skill_insight?: number
  skill_deception?: number
  skill_intimidation?: number
  fatigue?: number
  wounded?: 'none' | 'wounded' | 'badly_wounded'
}

const characters = ref<CharacterState[]>([])
const activeCharacter = ref<CharacterState | null>(null)
const characterLoading = ref(false)
const characterError = ref<string | null>(null)

// Clear active character when auth state changes (guest <-> logged transition)
watch(() => localStorage.getItem(TOKEN_KEY), (newToken, oldToken) => {
  if (newToken !== oldToken) {
    // Auth state changed, clear character state
    activeCharacter.value = null
    characters.value = []
  }
})

export function useCharacter() {
  const { user } = useUserSettings()

  /**
   * Returns the character description in the user's current language.
   * Falls back to the English description if the Spanish one is missing.
   */
  function localizedDescription(character: CharacterState): string {
    const lang = localStorage.getItem('narrative_language')
    if (lang === 'spanish' && character.description_es) {
      return character.description_es
    }
    return character.description
  }

  async function fetchAllCharacters() {
    characterLoading.value = true
    characterError.value = null
    try {
      const response = await api.get<CharacterState[]>('/character/my')
      characters.value = response.data
      
      // Determine active character: prefer is_active_for_user flag, fallback to user settings
      const activeByFlag = response.data.find((c: any) => c.is_active_for_user)
      const userActiveCharacterId = user.value?.active_character_id
      if (activeByFlag) {
        activeCharacter.value = activeByFlag
      } else if (userActiveCharacterId) {
        activeCharacter.value = response.data.find(c => c.id === userActiveCharacterId) || response.data[0] || null
      } else {
        activeCharacter.value = response.data[0] || null
      }
      
      return response.data
    } catch (err: any) {
      const message = err.response?.data?.error || err.message || i18n.global.t('errors.loadCharacters')
      characterError.value = message
      console.error('❌ Error loading characters:', err)
      throw err
    } finally {
      characterLoading.value = false
    }
  }

  async function fetchActiveCharacter() {
    characterLoading.value = true
    characterError.value = null
    try {
      const response = await api.get<CharacterState>('/character/active')
      activeCharacter.value = response.data
      return response.data
    } catch (err: any) {
      const message = err.response?.data?.error || err.message || i18n.global.t('errors.loadActiveCharacter')
      characterError.value = message
      console.error('❌ Error loading active character:', err)
      throw err
    } finally {
      characterLoading.value = false
    }
  }

  async function updateActiveCharacterPosition(lng: number, lat: number) {
    if (!activeCharacter.value) {
      throw new Error(i18n.global.t('errors.noActiveCharacter'))
    }
    characterLoading.value = true
    characterError.value = null
    try {
      const response = await api.put<CharacterState>('/character/active/position', {
        current_lng: lng,
        current_lat: lat
      })
      // Update the character in the array
      const index = characters.value.findIndex(c => c.id === activeCharacter.value!.id)
      if (index !== -1) {
        characters.value[index] = response.data
      }
      if (activeCharacter.value) {
        Object.assign(activeCharacter.value, response.data)
      } else {
        activeCharacter.value = response.data
      }
      return response.data
    } catch (err: any) {
      const message = err.response?.data?.error || err.message || i18n.global.t('errors.updatePosition')
      characterError.value = message
      console.error('❌ Error updating character position:', err)
      throw err
    } finally {
      characterLoading.value = false
    }
  }

  async function setActiveCharacter(id: number) {
    characterLoading.value = true
    characterError.value = null
    try {
      const response = await api.put<CharacterState>(`/character/${id}/active`)
      activeCharacter.value = response.data
      // Sync user settings local state
      if (user.value) {
        user.value.active_character_id = id
      }
      // Update is_active_for_user flag in local characters array so markers re-render
      characters.value = characters.value.map((c: any) => ({
        ...c,
        is_active_for_user: c.id === id
      }))
      return response.data
    } catch (err: any) {
      const message = err.response?.data?.error || err.message || i18n.global.t('errors.setActiveCharacter')
      characterError.value = message
      console.error('❌ Error setting active character:', err)
      throw err
    } finally {
      characterLoading.value = false
    }
  }

  async function resetCharacter(id: number) {
    characterLoading.value = true
    characterError.value = null
    try {
      const response = await api.post<CharacterState>(`/character/${id}/reset`)
      const updated = response.data

      // Update in both the list and the active ref
      const index = characters.value.findIndex(c => c.id === id)
      if (index !== -1) {
        characters.value[index] = updated
      }
      if (activeCharacter.value?.id === id) {
        activeCharacter.value = updated
      }
      return updated
    } catch (err: any) {
      const message = err.response?.data?.error || err.message || i18n.global.t('errors.resetCharacter')
      characterError.value = message
      console.error('❌ Error resetting character:', err)
      throw err
    } finally {
      characterLoading.value = false
    }
  }

  return {
    characters,
    activeCharacter,
    characterLoading,
    characterError,
    fetchAllCharacters,
    fetchActiveCharacter,
    updateActiveCharacterPosition,
    setActiveCharacter,
    resetCharacter,
    localizedDescription
  }
}
