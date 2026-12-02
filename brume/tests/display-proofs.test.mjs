import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const display = new URL('../hours/display/', import.meta.url);
const studio = new URL('../hours/studio/', import.meta.url);
const read = (path, base = display) => readFileSync(new URL(path, base));

test('the case study and the JavaScript-free viewer show the shipping artwork on first-party proof paths', () => {
  const markup = read('index.html', studio).toString();
  for (const [finish, size] of [['plum', '300x250'], ['amber', '728x90'], ['ivory', '320x50']]) {
    const proof = 'proofs/' + finish + '/' + size.replace('x', '-by-') + '/a/final.jpg';
    assert.ok(markup.includes('src="../display/' + proof + '"'));
    assert.deepEqual(read(proof), read('exports/brume-borrowed-hours-' + size + '-a.jpg'));
  }
  assert.ok(read('index.html').toString().includes('src="proofs/plum/300-by-250/a/final.jpg"'));
});

test('each delivery format has a matching web proof with all embedded images available', () => {
  const rows = read('delivery.csv').toString().trim().split(/\r?\n/).slice(1);
  for (const row of rows) {
    const [size, variant, format, asset, destination] = row.split(',');
    const finish = new URL(destination).searchParams.get('finish');
    const folder = new URL('proofs/' + finish + '/' + size.replace('x', '-by-') + '/' + variant.toLowerCase() + '/', display);
    if (format === 'zip') {
      const html = read('index.html', folder).toString();
      assert.match(html, /src="final\.jpg"/);
      assert.match(html, /src="opening\.jpg"/);
      assert.deepEqual(read('opening.jpg', folder), read('html5/plates/' + size + '-opening.jpg'));
    } else {
      assert.deepEqual(read({ jpg: 'final.jpg', gif: 'motion.gif' }[format], folder), read(asset));
    }
  }
});
