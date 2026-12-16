/**
 * Asset state colours, taken from the Okabe-Ito set so they stay distinct with
 * colour-blindness. State is also written beside each asset, never colour alone.
 */
export const STATE_STYLE: Record<string, { fill: string; stroke: string; label: string }> = {
  normal: { fill: '#ffffff', stroke: '#009e73', label: 'Working' },
  stressed: { fill: '#f0e442', stroke: '#8a6d00', label: 'Stressed' },
  failed: { fill: '#d55e00', stroke: '#6e3100', label: 'Failed' },
  lost: { fill: '#d55e00', stroke: '#6e3100', label: 'Service lost' },
  blocked: { fill: '#000000', stroke: '#d55e00', label: 'Road blocked' },
}
