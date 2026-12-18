import test from 'node:test';
import assert from 'node:assert/strict';
import {onTreeWalk} from '../web/walk.mjs';

test('the walk requires the reviewed municipal segment, even on a renamed or reassigned route', () => {
  const feature = {
    properties: {id: '362', name: 'Fort to Fort Trail'},
    geometry: {type: 'LineString', coordinates: [[-122.581334, 49.173423], [-122.578167, 49.171789]]}
  };
  assert.equal(onTreeWalk('langley', feature), true);
  feature.geometry.coordinates.reverse();
  assert.equal(onTreeWalk('langley', feature), true);
  assert.equal(onTreeWalk('surrey', feature), false);
  for (const change of [{id: '363'}, {name: 'Other path'}]) {
    assert.equal(onTreeWalk('langley', {...feature, properties: {...feature.properties, ...change}}), false);
  }
  feature.geometry.coordinates[0][0] += 0.001;
  assert.equal(onTreeWalk('langley', feature), false);
});
