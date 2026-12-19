import assert from 'node:assert';
import fs from 'node:fs';
const read = f => fs.readFileSync(new URL('../../' + f, import.meta.url), 'utf8');
for (const f of ['web/visual_post.js', 'web/comic_look.js']) {
  const s = read(f);
  assert.match(s, /checkFramebufferStatus/, f + ' probes framebuffer completeness');
  assert.match(s, /msaaOverride = 0/, f + ' degrades MSAA first');
  assert.match(s, /UnsignedByteType; hdr = false/, f + ' then LDR');
  assert.match(s, /fbFallback = 'direct:/, f + ' then direct render');
}
const game = read('web/game.js');
assert.match(game, /restoreContext\(\)/, 'context lost asks for restore');
assert.match(game, /rsw\.ctxReload/, 'one guarded reload if restore never comes');
assert.match(read('index.html'), /#c \{ position: fixed; inset: 0; z-index: 0;/, 'canvas stacking pinned');
console.log('black_world_test: 10/10 passed');
