/** The Bengaluru map both map views draw on: streets, every mapped building and the drain network. */
import { addProtocol, setWorkerUrl, type StyleSpecification } from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url'
import { Protocol } from 'pmtiles'

setWorkerUrl(workerUrl)
addProtocol('pmtiles', new Protocol().tile)

const TILES = `pmtiles://${new URL(`${import.meta.env.BASE_URL}tiles/city.pmtiles`, window.location.href).href}`

export const baseSources = (): StyleSpecification['sources'] => ({
  streets: { type: 'raster', tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'], tileSize: 256, maxzoom: 19, attribution: '© OpenStreetMap contributors' },
  city: { type: 'vector', url: TILES },
  // buildings for the whole city, loaded only for the part in view
  buildings: { type: 'vector', url: 'https://tiles.openfreemap.org/planet', attribution: 'OpenFreeMap © OpenMapTiles' },
})

export const baseLayers = (): StyleSpecification['layers'] => [
  { id: 'ground', type: 'background', paint: { 'background-color': '#eef2f6' } },
  { id: 'streets', type: 'raster', source: 'streets', paint: { 'raster-opacity': 0.55 } },
  { id: 'buildings', type: 'fill-extrusion', source: 'buildings', 'source-layer': 'building', minzoom: 13, paint: { 'fill-extrusion-color': '#b8c2d1', 'fill-extrusion-height': ['coalesce', ['get', 'render_height'], 0], 'fill-extrusion-base': ['coalesce', ['get', 'render_min_height'], 0], 'fill-extrusion-opacity': 0.75 } },
]
