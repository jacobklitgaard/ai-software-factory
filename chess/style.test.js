const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const css = fs.readFileSync(__dirname + '/style.css', 'utf8');

test('light squares orange, dark squares green', () => {
  assert.match(css, /\.square\.light\s*\{\s*background:\s*#ffe0b2;/);
  assert.match(css, /\.square\.dark\s*\{\s*background:\s*#3b7339;/);
});

test('coordinate labels contrast with their square', () => {
  assert.match(css, /\.square\.light \.coord\s*\{\s*color:\s*#3b7339;/);
  assert.match(css, /\.square\.dark \.coord\s*\{\s*color:\s*#ffe0b2;/);
});
