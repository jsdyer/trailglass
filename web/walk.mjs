// Allow small coordinate refinements and line reversal, but do not attach the
// dated inventory walk to another segment if the Township reuses an ID.
export function onTreeWalk(region, {properties, geometry}) {
  if (region !== 'langley' || properties.name !== 'Fort to Fort Trail' ||
      geometry.type !== 'LineString' || geometry.coordinates.length < 2) return false;
  const west = [-122.581334, 49.173423];
  const east = [-122.578167, 49.171789];
  const close = ([x, y], [a, b]) => Math.abs(x - a) < 0.0001 && Math.abs(y - b) < 0.0001;
  // December 22 reassigned #362 to Telegraph Trail. On another ID,
  // require both reviewed interior bends as well as the original end points.
  if (properties.id !== '362' &&
      ![[-122.580503,49.172926],[-122.579403,49.172429]].every(bend =>
        geometry.coordinates.some(point => close(point,bend)))) return false;
  const first = geometry.coordinates[0];
  const last = geometry.coordinates.at(-1);
  return (close(first, west) && close(last, east)) || (close(first, east) && close(last, west));
}
