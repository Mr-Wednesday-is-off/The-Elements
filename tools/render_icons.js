// Renders icons/*.svg to the PNG sizes the app needs. Needs Node and Playwright: node tools/render_icons.js
const { chromium } = require('playwright'); const fs = require('fs');
const dir = require('path').join(__dirname, '..', 'icons') + '/';
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const jobs = [['icon.svg','icon-512.png',512],['icon.svg','icon-192.png',192],['icon.svg','favicon-32.png',32],['maskable.svg','maskable-512.png',512],['apple.svg','apple-touch-icon.png',180]];
  for(const [src,out,sz] of jobs){
    const svg = fs.readFileSync(dir+src,'utf8');
    await p.setViewportSize({ width: sz, height: sz });
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace('width="512" height="512"', `width="${sz}" height="${sz}"`)}</body></html>`);
    await p.screenshot({ path: dir+out, omitBackground: true, clip:{x:0,y:0,width:sz,height:sz} });
  }
  await b.close(); console.log('icons done');
})();
