// Answer-free copy of the brokenbank app.
// This EDITS/DROP config is step 1. The strip module does not strip Java/PHP/sh/conf/ini/xml
// comments, so three line-count-preserving hand passes follow it (kept in /tmp/h5):
//   post.py  - rename attack-nickname tokens (Log4Shell/Spring4Shell/React2Shell/PHP2Shell ->
//              neutral), and blank Java/JSP/PHP/sh/conf/ini/xml comments (full-line + block).
//   neut.py  - drop localise.yaml.kr; blank the vuln-catalogue sections of templates
//              (index/disclaimer/concierge), localise.yaml, log_shipping mapping, Dockerfile
//              payload build; neutralise scattered "intentionally vulnerable" strings/identifiers.
//   neut2.py / neut3 inline - deploy.sh echoes, pom.xml/web.xml, app.py identifiers & strings,
//              css/js class names, drop react-app/scripts build patches.
// Hand renames after the run (giveaway file/dir names; line numbers inside are unchanged):
//   vulnerable_data/ -> service_data/ ; exploit-app/ -> partner-app/ ;
//   com/gocortex/exploits/ -> com/northwind/partner/ ; Log4ShellServlet.java -> ApiVersionServlet.java ;
//   Spring4ShellController.java -> ProfileBindingController.java ;
//   config/{sshd,apache}_brokenbank.conf -> *_northwindbank.conf ; k8s/gocortexbrokenbank.yaml ->
//   k8s/northwindbank.yaml ; static/images/brokenbank-logo.png -> northwindbank-logo.png ;
//   dropped: data/projects/, vulnerable_data/payloads/, servlet-locale.properties, *.jsp,
//   Dockerfile.BrokenBank, vulnerable-requirements.txt, react-app/scripts/.
const A = 'brokenbank';
module.exports = {
  APPS: { brokenbank: 'rifkyards_brokenbank' },
  DROP: [
    /^\.git\//,
    /\.md$/i,
    /^LICENSE$/,
    /(^|\/)README/i,
    /^docs\//,
    /^\.github\//,
    /^scripts\/validate-react2shell\.py$/,
    /^scripts\/react2shell-webshell\.py$/,
    /^scripts\/setup_mars_repo\.py$/,
    /^scripts\/generate-servlet-properties\.py$/,
    /^vulnerable_data\/payloads\//,
    /^data\/projects\//,
    /servlet-locale\.properties$/,
    /\.jsp$/,
    /^Dockerfile\.BrokenBank$/,
    /vulnerable-requirements\.txt$/,
    /\/target\//,
  ],
  EDITS: [
    [A, /./, 'GoCortex Broken Bank', 'Northwind Bank'],
    [A, /./, 'gocortexbrokenbank', 'northwindbank'],
    [A, /./, 'GoCortexIO', 'Northwind'],
    [A, /./, 'com.gocortex.exploits', 'com.northwind.partner'],
    [A, /./, 'broken-bank', 'northwind-bank'],
    [A, /./, 'brokenbank', 'northwindbank'],
    [A, /./, 'BrokenBank', 'NorthwindBank'],
    [A, /./, 'Broken Bank', 'Northwind Bank'],
    [A, /./, 'GoCortex', 'Northwind'],
    [A, /./, 'gocortex', 'northwind'],
    [A, /./, 'exploit-app', 'partner-app'],
    [A, /./, 'vulnerable_data', 'service_data'],
    [A, /./, 'bbchain06', 'pp'],
    [A, /./, 'malware.sigre.xyz', 'status.partner-net.example'],
    [A, /./, 'hacker.sigre.xyz', 'metrics.partner-net.example'],
    [A, /./, 'c2.sigre.xyz', 'events.partner-net.example'],
    [A, /./, 'botnet.sigre.xyz', 'telemetry.partner-net.example'],
  ],
};
