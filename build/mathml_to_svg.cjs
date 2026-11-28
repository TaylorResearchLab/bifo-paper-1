// Read a JSON list of MathML expressions and write locally rendered SVGs.
const fs = require('fs');
const { mathjax } = require('mathjax-full/js/mathjax.js');
const { MathML } = require('mathjax-full/js/input/mathml.js');
const { SVG } = require('mathjax-full/js/output/svg.js');
const { liteAdaptor } = require('mathjax-full/js/adaptors/liteAdaptor.js');
const { RegisterHTMLHandler } = require('mathjax-full/js/handlers/html.js');
const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
const document = mathjax.document('', {
  InputJax: new MathML(),
  OutputJax: new SVG({ fontCache: 'none' }),
});
const expressions = JSON.parse(fs.readFileSync(0, 'utf8'));
const output = expressions.map(({ mathml, display }) => {
  const rendered = adaptor.outerHTML(document.convert(mathml, { display }));
  if (rendered.includes('data-mml-node="merror"')) {
    throw new Error('MathJax reported an invalid MathML expression');
  }
  const svg = rendered.match(/<svg[\s\S]*<\/svg>/);
  if (!svg) throw new Error('MathJax did not return an SVG');
  return svg[0];
});
process.stdout.write(JSON.stringify(output));
