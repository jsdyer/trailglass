// Allow small coordinate refinements and line reversal, but do not attach the
// dated inventory walk to another segment if the Township reuses an ID.
export function onTreeWalk(region, {properties, geometry}) {
  if (region !== 'langley' || properties.id !== '362' || properties.name !== 'Fort to Fort Trail' ||
      geometry.type !== 'LineString' || geometry.coordinates.length < 2) return false;
  const west = [-122.581334, 49.173423];
  const east = [-122.578167, 49.171789];
  const close = ([x, y], [a, b]) => Math.abs(x - a) < 0.0001 && Math.abs(y - b) < 0.0001;
  const first = geometry.coordinates[0];
  const last = geometry.coordinates.at(-1);
  return (close(first, west) && close(last, east)) || (close(first, east) && close(last, west));
}
