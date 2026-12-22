// Drop any character into the world by id.
//
//   import { spawnCharacter } from './cast.js';
//   const annie = await spawnCharacter(modelPack, 'npc-annie', scene,
//     { position: { x: 4, y: 0, z: -2 }, heading: Math.PI });
//   annie.play('Walk');          // any clip in the shared pack
//   annie.update(dt);            // once per frame
//
// heading 0 faces +Z (south). Returns null if the model is missing, so the
// game stays playable. Ids are listed in web/cast_list.js.
import * as THREE from './three.module.js';
import { attachStoryRig, playBoundClip, rebindStoryPack } from './story_actors.js';
import { CAST } from './cast_list.js';

export { CAST };

export function castByGroup(group) {
  return CAST.filter((c) => c.group === group);
}

export async function spawnCharacter(modelPack, id, parent, opts = {}) {
  const tpl = modelPack ? await modelPack.load(id) : null;
  if (!tpl || !parent) return null;
  const figure = new THREE.Group();
  figure.name = 'cast:' + id;
  const p = opts.position;
  if (p) figure.position.set(p.x || 0, p.y || 0, p.z || 0);
  figure.rotation.y = opts.heading || 0;
  if (!attachStoryRig(figure, tpl, THREE, { enhance: opts.enhance, idleClip: opts.clip })) return null;
  parent.add(figure);
  const info = CAST.find((c) => c.id === id) || { id, name: id, role: '', group: 'extra' };
  return {
    ...info,
    figure,
    play: (clip, playOpts) => playBoundClip(figure, clip, 0, THREE, playOpts),
    update: (dt) => figure.userData.mixer.update(dt),
    // Call once if this spawned before the shared animation pack finished loading.
    rebind: () => rebindStoryPack(figure),
    remove: () => { figure.userData.mixer.stopAllAction(); figure.removeFromParent(); },
  };
}
