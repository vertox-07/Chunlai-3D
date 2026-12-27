const fs = require('node:fs')
const licenses = ['ZYKJ','THREE'].map(name=>fs.readFileSync('src/LICENSE-'+name+'.txt','utf8'))
require('esbuild').buildSync({
 entryPoints:['src/viewer.mjs'], bundle:true, minify:true, outfile:'docs/viewer.js',
 define:{BOUNDS_JSON:JSON.stringify(require('./src/bounds-14.json'))},
 legalComments:'inline', banner:{js:'/*\n'+licenses.join('\n')+'\n*/'}
})
fs.copyFileSync('src/viewer.tpl','docs/index.html')
