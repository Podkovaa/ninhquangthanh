/**
 * Ninh Quang Thành — Business Analyst Portfolio (Warm Editorial edition)
 * Google Apps Script web app. Serves the self-contained `index.html` in this
 * project and resolves the client router's initial view from URL parameters:
 *
 *   /exec                      → profile
 *   /exec?page=projects        → projects
 *   /exec?page=experience      → experience
 *   /exec?page=pm-delivery     → pm delivery
 *   /exec?case=ibm-bpm         → a case study
 *     (ibm-bpm | fund-product | larklink | minipos | nftify | future-engine)
 *
 * In-app navigation afterwards is fully client-side (hash + GAS history API —
 * the router in index.html supports both). Deep links on F5 work either way.
 */

// Browser-tab favicon for the GAS web app. The user page runs inside a sandbox
// iframe so ITS head/favicon never reaches the tab; setFaviconUrl on the wrapper
// is the only hook and it accepts a PUBLIC http(s) URL only (data: URIs are
// ignored). TODO: once the NQT favicon is hosted (e.g. Google Drive "anyone
// with the link"), paste its URL here — see gas/README.md.
var FAVICON_URL = "https://drive.google.com/thumbnail?id=1R0awJETfgd7b1phCBOWOuSjwvQICZR1r&sz=w64.png";

var ROUTES = [
  'profile', 'experience', 'projects', 'pm-delivery',
  'ibm-bpm', 'fund-product', 'larklink', 'minipos', 'nftify', 'future-engine'
];

function doGet(e) {
  const params = (e && e.parameter) || {};
  let route = 'profile';
  if (ROUTES.includes(params.case)) route = params.case;      // legacy links: ?case=…
  else if (ROUTES.includes(params.page)) route = params.page; // ?page=…
  else if (ROUTES.includes(params.route)) route = params.route;

  const source = HtmlService.createHtmlOutputFromFile('index').getContent();

  const out = HtmlService.createHtmlOutput(
    source.replace('data-initial-route="profile"', 'data-initial-route="' + route + '"')
  )
    .setTitle('Ninh Quang Thanh — Business Analyst Portfolio')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1, viewport-fit=cover')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);

  // Browser-tab favicon of a GAS web app: the user page runs inside a sandbox
  // iframe, so the page-head favicon never reaches the top document. The only
  // hook is setFaviconUrl on the wrapper. Try a data: URI; wrapped in try/catch
  // so doGet keeps working if the platform refuses this form.
  if (FAVICON_URL) { try { out.setFaviconUrl(FAVICON_URL); } catch (err) { console.warn('setFaviconUrl failed: ' + err); } }
  return out;
}
