<template>
  <div ref="mapViewerRoot" class="relative w-full h-screen bg-[var(--bg-parchment)]">
    <div ref="mapContainer" class="w-full h-full" style="min-height: 100vh;"></div>

    <MobileTopBar
      v-if="isMobile"
      :mode="mode || 'explore'"
      :is-guest="isGuest"
      :has-active-adventure="!!activeTripId"
      @open-character="showCharacterPage = true"
      @sign-in="goToLogin"
      @sign-out="showLogoutModal = true"
      @change-season="handleChangeSeason"
      @change-character="handleChangeCharacter"
      @go-to-explore="handleGoToExplore"
      @go-to-wander="handleGoToWander"
      @open-calendar="handleOpenCalendarMobile"
    />

    <CharacterActiveHud v-if="!isMobile && mode === 'wander' && activeCharacter" @open-character="showCharacterPage = true" />

    <DirectionsInput
      v-if="isDirectionsMode"
      :guest="isGuest"
      :explore="mode === 'explore'"
      :mobile="isMobile"
      @select-destination="handleDirectionsDestinationSelect"
      @exit="handleExitDirections"
      @start-adventure="handleStartAdventure"
      @login="goToLogin"
      @go-to-wander="handleGoToWander"
    />

    <ChapterViewer
      v-if="activeTripId"
      :trip-id="activeTripId"
      :mobile="isMobile"
      @close="activeTripId = null"
      @day-generated="handleDayGenerated"
    />

    <SearchInput
      v-if="!activeTripId && mode !== 'wander'"
      ref="searchInputRef"
      :mobile="isMobile"
      @select="handleSearchSelect"
      @clear="handleClearSearch"
    />

    <button
      v-if="isAdmin && mode === 'explore' && !isMobile"
      class="absolute top-4 left-4 z-[10000] px-3 py-1.5 border text-sm font-semibold"
      :class="georef.enabled.value ? 'bg-[#7c3aed] text-white border-[#7c3aed]' : 'bg-[#fffdf5] text-[#2b2015] border-[#b8a67a]'"
      @click="georef.toggle()"
    >
      Georef
    </button>

    <GeorefPanel
      v-if="isAdmin && georef.enabled.value"
      :georef="georef"
      :region-options="regionOptions"
      :location-types="locationTypes"
    />

    <div v-if="mode !== 'wander' && !isMobile" class="absolute top-4 right-[130px] z-[9999]">
      <CalendarPicker ref="calendarPickerRef" />
    </div>
    <div v-else-if="mode !== 'wander' && isMobile" class="hidden">
      <CalendarPicker ref="calendarPickerRef" />
    </div>

    <LocationSidebar
      v-if="selectedLocation && !isDirectionsMode && !georef.enabled.value"
      :location="selectedLocation"
      :mobile="isMobile"
      @close="handleCloseSidebar"
      @directions="handleDirectionsClick"
    />

    <MapLoadingOverlay
      :loading="loading"
      :error="combinedError"
    />

    <Loader
      v-if="adventureLoading"
      variant="fullscreen"
      size="lg"
      :phrases="adventurePhrases"
    />

    <Modal
      v-if="showCancelForDirectionsModal"
      :title="t('map.abandon.title')"
      size="sm"
      @close="showCancelForDirectionsModal = false"
    >
      <div class="px-6 py-4 font-book text-ink-black text-sm leading-relaxed">
        <p>{{ t('map.abandon.directions.line1') }}</p>
        <p class="mt-2 text-ink-brown">{{ t('map.abandon.directions.line2') }}</p>
        <p class="mt-2 font-semibold">{{ t('map.abandon.directions.line3') }}</p>
      </div>
      <div class="px-6 pb-5 flex gap-3 justify-end">
        <Button variant="outline" size="sm" @click="showCancelForDirectionsModal = false">{{ t('map.abandon.directions.keep') }}</Button>
        <Button variant="danger" size="sm" @click="handleConfirmCancelForDirections">{{ t('map.abandon.directions.abandon') }}</Button>
      </div>
    </Modal>

    <Modal
      v-if="showSwitchCharacterModal"
      :title="t('map.abandon.title')"
      size="sm"
      @close="showSwitchCharacterModal = false"
    >
      <div class="px-6 py-4 font-book text-ink-black text-sm leading-relaxed">
        <p>{{ t('map.abandon.switch.line1') }}</p>
        <p class="mt-2 text-ink-brown">{{ t('map.abandon.switch.line2') }}</p>
        <p class="mt-2 font-semibold">{{ t('map.abandon.switch.line3') }}</p>
      </div>
      <div class="px-6 pb-5 flex gap-3 justify-end">
        <Button variant="outline" size="sm" @click="showSwitchCharacterModal = false">{{ t('map.abandon.switch.stay') }}</Button>
        <Button variant="danger" size="sm" @click="handleConfirmSwitchCharacter">{{ t('map.abandon.switch.abandon') }}</Button>
      </div>
    </Modal>

    <SeasonSelectModal
      v-if="showSeasonSelector"
      @confirm="showSeasonSelector = false"
      @cancel="showSeasonSelector = false"
    />

    <CharacterSelectModal
      v-if="showCharacterSelectModal"
      :is-onboarding="false"
      @confirm="() => handleCharacterSelected()"
      @cancel="showCharacterSelectModal = false"
    />

    <Modal
      v-if="showChangeSeasonModal"
      :title="t('map.abandon.title')"
      size="sm"
      @close="showChangeSeasonModal = false"
    >
      <div class="px-6 py-4 font-book text-ink-black text-sm leading-relaxed">
        <p>{{ t('map.abandon.season.line1') }}</p>
        <p class="mt-2 text-ink-brown">{{ t('map.abandon.season.line2') }}</p>
        <p class="mt-2 font-semibold">{{ t('map.abandon.season.line3') }}</p>
      </div>
      <div class="px-6 pb-5 flex gap-3 justify-end">
        <Button variant="outline" size="sm" @click="showChangeSeasonModal = false">{{ t('map.abandon.season.stay') }}</Button>
        <Button variant="danger" size="sm" @click="handleConfirmChangeSeason">{{ t('map.abandon.season.abandon') }}</Button>
      </div>
    </Modal>

    <Modal
      v-if="showLogoutModal"
      :title="t('map.abandon.logout.title')"
      size="sm"
      @close="showLogoutModal = false"
    >
      <div class="px-6 py-4 font-book text-ink-black text-sm leading-relaxed">
        <p>{{ t('map.abandon.logout.line1') }}</p>
        <p class="mt-2 text-ink-brown">{{ t('map.abandon.logout.line2') }}</p>
        <p class="mt-2 font-semibold">{{ t('map.abandon.logout.line3') }}</p>
      </div>
      <div class="px-6 pb-5 flex gap-3 justify-end">
        <Button variant="outline" size="sm" @click="showLogoutModal = false">{{ t('map.abandon.logout.stay') }}</Button>
        <Button variant="danger" size="sm" @click="handleConfirmLogout">{{ t('map.abandon.logout.signOut') }}</Button>
      </div>
    </Modal>

    <!-- Options dropdown (desktop only; mobile uses MobileTopBar) -->
    <OptionsDropdown
      v-if="!isMobile"
      :mode="mode || 'explore'"
      :is-guest="isGuest"
      :has-active-adventure="!!activeTripId"
      :show-all-locations="showAllLocations"
      @sign-in="goToLogin"
      @sign-out="showLogoutModal = true"
      @change-season="handleChangeSeason"
      @change-character="handleChangeCharacter"
      @go-to-explore="handleGoToExplore"
      @go-to-wander="handleGoToWander"
      @toggle-show-all-locations="handleToggleShowAllLocations"
    />

    <CharacterPage
      v-if="showCharacterPage && activeCharacter"
      :character="activeCharacter"
      @close="showCharacterPage = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import { MAPLIBRE_CONFIG, MAPLIBRE_CONFIG_WANDER } from '@/shared/config/maplibre'
import { useMapLayers, useMapEvents, useMapMarkers, useMapDataLoading, useMapHover } from '../model'
import type { MapMode } from '../model/useMapLayers'
import { fetchLocationDetailsAtPoint, fetchRegionDetailsAtPoint } from '../model/useLocationDetails'
import { SearchInput } from '@/widgets/search-input'
import { LocationSidebar } from '@/widgets/location-sidebar'
import { DirectionsInput } from '@/widgets/directions-input'
import { CalendarPicker } from '@/widgets/calendar-picker'
import { ChapterViewer, useTrips } from '@/features/trip-play'
import { useDirections } from '@/features/directions/model/useDirections'
import { useGlobalClimateTime } from '@/entities/climate/model/useGlobalClimateTime'
import { useCharacter } from '@/entities/character/model/useCharacter'
import { useUserSettings } from '@/entities/user/model/useUserSettings'
import { useCharacterAnimation } from '@/widgets/map-viewer/model/useCharacterAnimation'
import {
  drawCompletedRoute,
  drawRemainingRoute,
  clearCompletedRoute,
  clearRemainingRoute,
  drawDirectionsRoute,
  clearDirectionsRoute,
  clearAllTripRoutes,
} from '@/widgets/map-viewer/model/useMapRoutes'
import CharacterActiveHud from '@/widgets/map-viewer/ui/CharacterActiveHud.vue'
import MobileTopBar from '@/widgets/map-viewer/ui/MobileTopBar.vue'
import CharacterPage from '@/widgets/map-viewer/ui/CharacterPage.vue'
import { useBreakpoint } from '@/shared/lib/useBreakpoint'
import MapLoadingOverlay from './MapLoadingOverlay.vue'
import SeasonSelectModal from '@/pages/welcome/SeasonSelectModal.vue'
import CharacterSelectModal from '@/pages/welcome/CharacterSelectModal.vue'
import OptionsDropdown from '@/widgets/map-viewer/ui/OptionsDropdown.vue'
import { Loader } from '@/shared/ui/loader'
import { usePlaceGeoref, GeorefPanel } from '@/features/place-georef'
import { useHiddenLocations } from '@/features/location-management'
import { useHiddenLocationLayer } from '../model/layers/useHiddenLocationLayer'
import { Modal } from '@/shared/ui/modal'
import { Button } from '@/shared/ui/button'
import { useAuth } from '@/features/auth'
import { applyModeTheme } from '@/app/theme/applyModeTheme'
import type { SearchResult } from '@/entities/search'
import type { LocationDetails } from '@/widgets/location-sidebar'

const props = defineProps<{
  mode?: MapMode
}>()

const { t } = useI18n()

const mapContainer = ref<HTMLDivElement | null>(null)
const mapViewerRoot = ref<HTMLDivElement | null>(null)
const selectedLocation = ref<LocationDetails | null>(null)
let map: maplibregl.Map | null = null

const mapConfig = computed(() => {
  return props.mode === 'wander' ? MAPLIBRE_CONFIG_WANDER : MAPLIBRE_CONFIG
})

// Apply dual-mode theme variables to the container so child components adapt automatically
watch(() => props.mode, (newMode) => {
  applyModeTheme(mapViewerRoot.value, newMode || 'explore')
}, { immediate: true })

const { isDirectionsMode, origin, startDirections, exitDirections, setOrigin, setDestination, routeData, routeError, configureForMode } = useDirections()
const { isMobile } = useBreakpoint()

// Guest mode: no auth token present. In this mode there is no active character,
// so directions use a map-click origin and the "Start Adventure" flow is hidden.
const isGuest = computed(() => props.mode !== 'wander' && !localStorage.getItem('me-auth-token'))

// Adventure / trip generation
const { createTrip, generateDay, getTrip } = useTrips()
const activeTripId = ref<string | null>(null)
const { currentClimateTime, timestampISO } = useGlobalClimateTime()
const lastSelectedCoordinates = ref<[number, number] | null>(null)
const pendingDestinationLocation = ref<LocationDetails | null>(null)
const adventureLoading = ref(false)
const showCancelForDirectionsModal = ref(false)
const showSwitchCharacterModal = ref(false)
const pendingSwitchCharacterId = ref<number | null>(null)
const showSeasonSelector = ref(false)
const showLogoutModal = ref(false)
const showChangeSeasonModal = ref(false)
const showCharacterSelectModal = ref(false)
const showCharacterPage = ref(false)
const calendarPickerRef = ref<InstanceType<typeof CalendarPicker> | null>(null)

function handleOpenCalendarMobile() {
  calendarPickerRef.value?.open()
}

const adventurePhrases = computed(() => [
  t('map.phrases.0'),
  t('map.phrases.1'),
  t('map.phrases.2'),
  t('map.phrases.3'),
  t('map.phrases.4'),
])

// Auth
const { logout, isAdmin } = useAuth()
const router = useRouter()

function goToLogin() {
  router.push('/login')
}

// Character / Company state
const { characters, activeCharacter, fetchAllCharacters, setActiveCharacter } = useCharacter()
const { user, fetchUserSettings, saveUserSettings } = useUserSettings()

// Animation
const {
  isAnimating,
  characterMarkers,
  updateCharacterMarkers,
  removeAllMarkers,
  startAnimation,
  cancelCurrentAnimation,
} = useCharacterAnimation()

// Composables refactorizados
const { addMarker, removeMarker } = useMapMarkers()
const {
  locations,
  biomes,
  altitude,
  regions,
  roads,
  water,
  loading,
  error,
  loadAllData
} = useMapDataLoading()

// Map composables
const { initializeLayers, removeLayers, locationLayer, biomeLayer, regionLayer, roadLayer, waterLayer, altitudeLayer } = useMapLayers()
const { setupClickHandler } = useMapEvents()
const { hoveredRegionId, attachHover } = useMapHover()

// Admin georef (ficha positioning) — active only for isAdmin users in explore
const georef = usePlaceGeoref()

// Admin "Show all locations": ghosts in the points `visible_in_map` hides,
// fetched lazily on first enable (the endpoint is admin-gated).
const showAllLocations = ref(false)
const { loadHiddenLocations } = useHiddenLocations()
const hiddenLocationLayer = useHiddenLocationLayer()

async function handleToggleShowAllLocations() {
  showAllLocations.value = !showAllLocations.value
  if (!map) return
  if (!showAllLocations.value) {
    hiddenLocationLayer.removeHiddenLocationsLayer(map)
    return
  }
  try {
    const data = await loadHiddenLocations()
    if (data && showAllLocations.value) {
      hiddenLocationLayer.addHiddenLocationsLayer(map, data)
    }
  } catch (err) {
    console.error('Failed to load hidden locations:', err)
    showAllLocations.value = false
  }
}
const regionOptions = computed(() =>
  (regions.value?.features ?? [])
    .map((f) => ({ id: f.properties?.id, name: f.properties?.name }))
    .filter((r): r is { id: number; name: string } => r.id != null && !!r.name)
    .sort((a, b) => a.name.localeCompare(b.name))
)
const locationTypes = computed(() =>
  [...new Set((locations.value?.features ?? [])
    .map((f) => f.properties?.type)
    .filter((t): t is string => !!t))].sort()
)

// Click selection (red) and hover (neutral) write the same outline paint —
// keep both ids in refs so a single watcher owns the layer update.
const selectedRegionId = ref<number | null>(null)
watch([selectedRegionId, hoveredRegionId], () => {
  if (map) {
    regionLayer.highlightRegionBorder(map, selectedRegionId.value, hoveredRegionId.value)
  }
})

const mapError = ref<string | null>(null)
const combinedError = computed(() => mapError.value || error.value)
const layersInitialized = ref(false)

function handleAddMarker(lng: number, lat: number) {
  if (!map) return
  addMarker(map, lng, lat)
  lastSelectedCoordinates.value = [lng, lat]

  if (!isDirectionsMode.value) return

  // The click handler resolves the point's details before calling us, so the
  // pending details are fresh — consume them now to name the point after the
  // place/region it sits in instead of a bare "Point [lng, lat]".
  const pending = pendingDestinationLocation.value
  pendingDestinationLocation.value = null

  const coordsLabel = t('map.pointLabel', { lng: lng.toFixed(2), lat: lat.toFixed(2) })
  const name = pending && pending.name && pending.name !== 'Unknown Location'
    ? pending.name
    : pending?.region?.name || coordsLabel
  const type = pending?.type === 'Region'
    ? 'region'
    : pending && pending.type !== 'point' ? 'location' : 'custom'

  // In explore/guest mode there is no active character, so the first map
  // click sets the origin. Once an origin exists, further clicks set the
  // destination (Google Maps-style).
  if ((isGuest.value || props.mode === 'explore') && !origin.value) {
    setOrigin({ name, type: 'custom', coordinates: [lng, lat] })
    return
  }

  // On foot, water can be clicked (marker + info) but never travelled to.
  // Named locations are exempt — some sit on water by design (lake towns).
  const isNamedLocation = !!pending && pending.type !== 'point' && pending.type !== 'Region'
  if (pending?.water && !isNamedLocation) {
    routeError.value = t('directions.waterDestination')
    return
  }

  setDestination({ name, type, coordinates: [lng, lat] })
}

function updateCharacterMarker() {
  if (!map) return
  updateCharacterMarkers(map, characters.value)
  // Re-attach click handlers for character switching
  characters.value.forEach((character) => {
    const isActive = user.value?.active_character_id
      ? user.value.active_character_id === character.id
      : character.id === activeCharacter.value?.id
    const marker = characterMarkers.get(character.id)
    if (marker && !isActive) {
      marker.getElement().addEventListener('click', (e) => {
        e.stopPropagation()
        if (activeTripId.value) {
          pendingSwitchCharacterId.value = character.id
          showSwitchCharacterModal.value = true
        } else {
          setActiveCharacter(character.id)
        }
      })
    }
  })
}

function startCharacterTravelAnimation(day: any) {
  if (!map) return
  startAnimation(map, day, activeTripId.value)
}

defineExpose({ startCharacterTravelAnimation })

function handleDayGenerated(day: any) {
  startCharacterTravelAnimation(day)
}

watch(characters, () => {
  // Don't recreate markers while animation is in progress
  if (!isAnimating.value) {
    updateCharacterMarker()
  }
}, { deep: true })

watch(activeTripId, (newTripId, oldTripId) => {
  if (map) {
    if (newTripId === null && oldTripId !== null) {
      // Trip was deactivated, clear the routes
      clearCompletedRoute(map)
      clearRemainingRoute(map)
    }
  }
})

onMounted(async () => {
  // Apply the correct theme variables once the container is mounted
  applyModeTheme(mapViewerRoot.value, props.mode || 'explore')

  if (!mapContainer.value) return

  try {
    map = new maplibregl.Map({
      container: mapContainer.value,
      ...mapConfig.value
    })

    map.addControl(new maplibregl.NavigationControl(), 'bottom-right')
    map.addControl(new maplibregl.ScaleControl(), 'bottom-left')

    map.on('load', async () => {
      try {
        await loadAllData()

        // Initialize all layers based on mode
        initializeLayers(map!, {
          regions: regions.value,
          biomes: biomes.value,
          water: water.value,
          roads: roads.value,
          locations: locations.value
        }, props.mode || 'explore')

        // Add region outline last to be on top of all layers (only in explore mode)
        if (props.mode !== 'wander') {
          const regionsData = regions.value
          if (regionsData) {
            regionLayer.addRegionsOutline(map!, regionsData)
          }
        }

        // Setup events
        setupClickHandler(map!, handleLocationClick, handleAddMarker, () => timestampISO.value, props.mode || 'explore', () => georef.enabled.value)

        // Admin georef owns its own click: position the active ficha, or open
        // an already-positioned one.
        map!.on('click', (e) => {
          if (georef.enabled.value) {
            georef.onMapClick(e.lngLat, [e.point.x, e.point.y])
          }
        })
        georef.attachMap(map!, regions.value)

        // Hover shows a name-only popup and a neutral region border. Wander
        // mode already reveals names via its own hover labels — skip there.
        if (props.mode !== 'wander') {
          attachHover(map!, new maplibregl.Popup({
            closeButton: false,
            closeOnClick: false,
            className: 'map-hover-popup'
          }), () => georef.enabled.value)
        }

        // Load and display character/company cursor (only in wander mode)
        if (props.mode === 'wander') {
          try {
            await fetchUserSettings()
            await fetchAllCharacters()
            updateCharacterMarker()
            // Restore active trip from user settings if the active character has one
            const savedTripId = user.value?.active_trip_id
            if (savedTripId && activeCharacter.value) {
              activeTripId.value = savedTripId
              // Draw the completed and remaining routes
              if (user.value?.active_trip?.route) {
                drawRemainingRoute(map!, user.value.active_trip.route)
                drawCompletedRoute(map!, user.value.active_trip.route_completed)
              }
            }
          } catch (err) {
            console.error('Failed to load character position:', err)
          }
        }

        // Initialize directions with mode-aware isolation:
        // explore always starts empty; wander loads from DB.
        configureForMode(props.mode || 'explore')

        layersInitialized.value = true
      } catch (err) {
        console.error('Failed to load map data:', err)
        mapError.value = t('map.loadFailed')
      }
    })

    map.on('error', (e) => {
      console.error('MapLibre error:', e)
      mapError.value = t('map.initError')
    })
  } catch (err) {
    console.error('Error initializing map:', err)
    mapError.value = t('map.initFailed')
  }
})

watch(locations, (newLocations) => {
  if (newLocations && map && layersInitialized.value) {
    locationLayer.addLocationsLayer(map!, newLocations, props.mode || 'explore')
  }
})

watch(altitude, (newAltitude) => {
  if (newAltitude && map && layersInitialized.value) {
    altitudeLayer.addAltitudeLayer(map!, newAltitude)
  }
})

watch(biomes, (newBiomes) => {
  if (newBiomes && map && layersInitialized.value) {
    biomeLayer.addBiomesLayer(map!, newBiomes)
  }
})


watch(regions, (newRegions) => {
  if (newRegions && map && layersInitialized.value) {
    regionLayer.addRegionsLayer(map!, newRegions)
  }
})

watch(roads, (newRoads) => {
  if (newRoads && map && layersInitialized.value) {
    roadLayer.addRoadsLayer(map!, newRoads)
  }
})

watch(water, (newWater) => {
  if (newWater && map && layersInitialized.value) {
    waterLayer.addWaterLayer(map!, newWater)
  }
})

watch(currentClimateTime, () => {
  if (selectedLocation.value && lastSelectedCoordinates.value) {
    refreshLocationDetails(
      lastSelectedCoordinates.value[0],
      lastSelectedCoordinates.value[1]
    )
  }
})


watch(routeData, (newRoute) => {
  if (map) {
    if (newRoute) {
      drawDirectionsRoute(map, newRoute)
    } else {
      clearDirectionsRoute(map)
    }
  }
})

onUnmounted(() => {
  cancelCurrentAnimation()
  removeAllMarkers()
  if (map) {
    clearDirectionsRoute(map)
    clearAllTripRoutes(map)
    removeMarker()
    hiddenLocationLayer.removeHiddenLocationsLayer(map)
    removeLayers(map)
    map.remove()
    map = null
  }
})

function handleSearchSelect(result: SearchResult) {
  if (!map) return

  // While picking a route, the searched name becomes the point's name —
  // otherwise the destination field would show raw coordinates.
  if (isDirectionsMode.value) {
    pendingDestinationLocation.value = {
      name: result.name,
      type: result.type === 'region' ? 'Region' : 'location',
    } as LocationDetails
  }

  if (result.type === 'location') {
    // Reset region border highlight
    selectedRegionId.value = null

    // Zoom fijo para locations (Point)
    const coords = (result.geometry as GeoJSON.Point).coordinates
    map.flyTo({
      center: [coords[0], coords[1]],
      zoom: 10,
      duration: 1000
    })

    // Add marker at location
    handleAddMarker(coords[0], coords[1])

    // Fetch location details after flyTo completes
    map.once('moveend', () => {
      fetchLocationDetails(coords[0], coords[1])
    })
  } else if (result.type === 'region') {
    // Zoom dinámico con fitBounds para regions (Polygon)
    const coords = (result.geometry as GeoJSON.Polygon).coordinates[0]
    const bounds = coords.reduce((bounds, coord) => {
      bounds.extend(coord as [number, number])
      return bounds
    }, new maplibregl.LngLatBounds())

    map.fitBounds(bounds, {
      padding: 50,
      duration: 1000
    })

    // Calculate center of bounds and add marker
    const center = bounds.getCenter()
    map.once('moveend', () => {
      handleAddMarker(center.lng, center.lat)
      // Highlight the selected region border in red
      selectedRegionId.value = result.id as number
    })
  }
}

function handleLocationClick(location: LocationDetails) {
  if (isDirectionsMode.value) {
    pendingDestinationLocation.value = location
    return
  }

  selectedLocation.value = location

  // Highlight region border if this is a region
  selectedRegionId.value = location.type === 'Region' && location.regionId
    ? location.regionId
    : null
}

function handleClearSearch() {
  selectedLocation.value = null
  removeMarker()
  selectedRegionId.value = null
}

function handleCloseSidebar() {
  selectedLocation.value = null
  removeMarker()
  exitDirections()
  selectedRegionId.value = null
}

function handleDirectionsClick() {
  if (!selectedLocation.value || !lastSelectedCoordinates.value) return
  if (activeTripId.value) {
    showCancelForDirectionsModal.value = true
    return
  }
  _doStartDirections()
}

function _doStartDirections() {
  if (!selectedLocation.value || !lastSelectedCoordinates.value) return
  startDirections({
    id: selectedLocation.value.regionId,
    name: selectedLocation.value.name,
    type: selectedLocation.value.type === 'Region' ? 'region' : 'location',
    coordinates: lastSelectedCoordinates.value
  })
  selectedLocation.value = null
}

async function handleConfirmSwitchCharacter() {
  if (!pendingSwitchCharacterId.value) return
  try {
    await saveUserSettings({ active_trip_id: null })
    activeTripId.value = null
    if (map) {
      clearCompletedRoute(map)
      clearRemainingRoute(map)
    }
    await setActiveCharacter(pendingSwitchCharacterId.value)
    showSwitchCharacterModal.value = false
    pendingSwitchCharacterId.value = null
  } catch (err) {
    console.error('Failed to switch character:', err)
  }
}

async function handleConfirmCancelForDirections() {
  try {
    await saveUserSettings({ active_trip_id: null })
    activeTripId.value = null
    showCancelForDirectionsModal.value = false
    _doStartDirections()
  } catch (err) {
    console.error('Failed to cancel adventure for directions:', err)
  }
}

function handleDirectionsDestinationSelect(point: any) {
  if (map && point) {
    map.flyTo({
      center: point.coordinates,
      zoom: 10,
      duration: 1000
    })
    addMarker(map, point.coordinates[0], point.coordinates[1])
  }
}

function handleExitDirections() {
  exitDirections()
  selectedLocation.value = null
  removeMarker()
  selectedRegionId.value = null
}

async function handleStartAdventure(payload: { origin: any; destination: any; language: string }) {
  const { origin, destination, language } = payload
  if (!origin?.coordinates || !destination?.coordinates) return

  try {
    adventureLoading.value = true
    const trip = await createTrip({
      name: `${origin.name} to ${destination.name}`,
      start: { lng: origin.coordinates[0], lat: origin.coordinates[1] },
      end: { lng: destination.coordinates[0], lat: destination.coordinates[1] },
      transport_mode: 'walk',
      start_date: timestampISO.value,
    })
    // Fetch the trip to get the route data
    const tripData = await getTrip(trip.id)
    // Draw the completed and remaining routes
    if (map && tripData?.route) {
      drawRemainingRoute(map, tripData.route)
      drawCompletedRoute(map, tripData.route_completed)
    }
    // Generate the first chapter
    const newDay = await generateDay(trip.id, { language })
    // Start animation with the first day's route
    if (newDay?.geometry) {
      startCharacterTravelAnimation(newDay)
    }
    activeTripId.value = trip.id
    handleExitDirections()
  } catch (err) {
    console.error('Failed to start adventure:', err)
  } finally {
    adventureLoading.value = false
  }
}

function handleConfirmLogout() {
  showLogoutModal.value = false
  logout()
}

async function handleConfirmChangeSeason() {
  try {
    await saveUserSettings({ active_trip_id: null })
    activeTripId.value = null
    if (map) {
      clearCompletedRoute(map)
      clearRemainingRoute(map)
    }
    showChangeSeasonModal.value = false
    showSeasonSelector.value = true
  } catch (err) {
    console.error('Failed to cancel adventure for season change:', err)
  }
}

async function handleCharacterSelected() {
  showCharacterSelectModal.value = false
  // Character is already set by the modal's internal logic
}

function handleChangeSeason() {
  if (activeTripId.value) {
    showChangeSeasonModal.value = true
  } else {
    showSeasonSelector.value = true
  }
}

function handleChangeCharacter() {
  if (activeTripId.value) {
    showSwitchCharacterModal.value = true
  } else {
    showCharacterSelectModal.value = true
  }
}

function handleGoToExplore() {
  router.push('/explore')
}

function handleGoToWander() {
  router.push('/wander')
}

async function fetchLocationDetails(lng: number, lat: number) {
  if (!map) return

  const locationDetails = await fetchLocationDetailsAtPoint(map, lng, lat, timestampISO.value)
  if (locationDetails) {
    selectedLocation.value = locationDetails
  }
}

// Refresh the currently open sidebar when the climate time changes.
// Must use the same fetcher that produced the original sidebar, otherwise a
// region click (fetchRegionDetailsAtPoint) gets re-fetched as a generic
// location (fetchLocationDetailsAtPoint) and the name becomes "Unknown Location".
async function refreshLocationDetails(lng: number, lat: number) {
  if (!map) return

  const isRegion = selectedLocation.value?.type === 'Region'
  const details = isRegion
    ? await fetchRegionDetailsAtPoint(map, lng, lat, timestampISO.value)
    : await fetchLocationDetailsAtPoint(map, lng, lat, timestampISO.value)

  if (details) {
    selectedLocation.value = details
  }
}
</script>

<style scoped>
/* Hover popup: name-only chip, no arrow, no close button */
:deep(.map-hover-popup .maplibregl-popup-tip) {
  display: none;
}
:deep(.map-hover-popup .maplibregl-popup-content) {
  padding: 4px 10px;
  font-size: 13px;
  pointer-events: none;
}

/* Sobrescribir estilos globales de #app que interfieren con el posicionamiento absoluto */
:deep(.search-container) {
  position: absolute !important;
  top: 1rem !important;
  left: 1rem !important;
  z-index: 9999 !important;
}
</style>
