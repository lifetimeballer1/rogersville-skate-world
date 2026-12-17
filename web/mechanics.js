// Physical vehicle entry (mechanics slice): in survival, cars are NOT
// spawned from a menu — you run up to a parked placement car and drive it.
// Skate/bike/longboard/ebike stay carry-on items (always switchable).
// Pure helpers only; game.js owns the state, placement_consumer.js owns
// the parked instances. Heading frames (see game.js movement):
//   placement heading_deg: dir = (cos rad, sin rad), rad = deg * pi/180
//   player.h:              dir = (sin h, cos h)

export const CAR_TYPES = ['car', 'pickup', 'suv', 'police', 'taxi', 'farm', 'trail', 'atv'];
export const isCarType = t => CAR_TYPES.includes(t);

// Distance from a scene point to a parked car's body rectangle (0 inside).
export function distToCarBody(car, x, y) {
  const rad = car.heading_deg * Math.PI / 180;
  const fx = Math.cos(rad), fy = Math.sin(rad);
  const dx = x - car.anchor[0], dy = y - car.anchor[1];
  const along = Math.abs(dx * fx + dy * fy) - car.length_m / 2;
  const across = Math.abs(-dx * fy + dy * fx) - car.width_m / 2;
  if (along <= 0 && across <= 0) return 0;
  return Math.hypot(Math.max(along, 0), Math.max(across, 0));
}

// Nearest parked car whose body is within maxDist of (x, y); null if none.
// Touch-reach radius: close enough that "run up and tap" feels physical,
// far enough that driving past a row doesn't grab one.
export function nearestParkedCar(cars, x, y, maxDist = 2.4) {
  let best = null, bestD = maxDist;
  for (const car of cars || []) {
    const d = distToCarBody(car, x, y);
    if (d <= bestD) { best = car; bestD = d; }
  }
  return best;
}

// Parked records carry no vehicle class; map by body length.
export function carTypeForParked(car) {
  if (car.length_m >= 5.6) return 'pickup';
  if (car.length_m >= 5.0) return 'suv';
  return 'car';
}

export function headingDegToPlayerH(deg) {
  const rad = deg * Math.PI / 180;
  return Math.atan2(Math.cos(rad), Math.sin(rad)); // dir (sin h, cos h)
}

export function playerHToHeadingDeg(h) {
  const deg = Math.atan2(Math.cos(h), Math.sin(h)) * 180 / Math.PI;
  return ((deg % 360) + 360) % 360;
}

// Step-out spot beside the car so the parked body never reappears on the
// player: perpendicular offset past the door (width/2 + 0.7 m).
export function exitSideOffset(x, y, h, widthM) {
  const d = widthM / 2 + 0.7;
  return { x: x + Math.cos(h) * d, y: y - Math.sin(h) * d };
}
