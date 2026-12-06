// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted). Upstream catalogs remain source inputs.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [root, keysPath] = process.argv.slice(2);
if (!root || !keysPath || !path.isAbsolute(root) || !path.isAbsolute(keysPath)) throw Error('absolute catalog root and key list required');
const keys = JSON.parse(fs.readFileSync(keysPath, 'utf8'));
if (!Array.isArray(keys) || new Set(keys).size !== keys.length) throw Error('invalid identity key list');
const languages = {
  en: ['Play the launch animation when Ember Browser opens', 'Shows the Ember Browser icon once when the first start page opens. Skipped when reduced motion is enabled.', 'Usage statistics are not sent by Ember Browser.', 'Updates are managed by system packages. Search suggestions are optional and can be changed in Settings.', 'Ember Browser uses Chromium through Electron. Electron and Chromium are updated with system packages.', 'Ember Browser connects to websites you open. Searches and enabled suggestions go to your selected search provider; DNS uses your configured provider.', "Usage statistics are not sent. Sync and tab handoff are available only in official Blanc builds.", "Sync is unavailable in Ember Browser; the upstream service supports official Blanc builds only."],
  de: ['Startanimation beim Öffnen von Ember Browser abspielen', 'Zeigt das Ember-Browser-Symbol einmal auf der ersten Startseite. Bei reduzierter Bewegung wird dies übersprungen.', 'Ember Browser sendet keine Nutzungsstatistiken.', 'Updates werden über Systempakete verwaltet. Suchvorschläge sind optional und in den Einstellungen änderbar.', 'Ember Browser verwendet Chromium über Electron. Electron und Chromium werden über Systempakete aktualisiert.', 'Ember Browser verbindet sich mit geöffneten Websites. Suchen und aktivierte Vorschläge gehen an den gewählten Suchanbieter; DNS nutzt den konfigurierten Anbieter.', "Es werden keine Nutzungsstatistiken gesendet. Synchronisierung und Tab-Übergabe sind nur in offiziellen Blanc-Versionen verfügbar.", "Synchronisierung ist in Ember Browser nicht verfügbar; der Dienst unterstützt nur offizielle Blanc-Versionen."],
  es: ['Reproducir la animación al abrir Ember Browser', 'Muestra el icono de Ember Browser una vez en la primera página de inicio. Se omite si se reduce el movimiento.', 'Ember Browser no envía estadísticas de uso.', 'Las actualizaciones se gestionan con paquetes del sistema. Las sugerencias de búsqueda son opcionales y se cambian en Ajustes.', 'Ember Browser usa Chromium mediante Electron. Electron y Chromium se actualizan con paquetes del sistema.', 'Ember Browser se conecta a los sitios que abres. Las búsquedas y sugerencias activadas van al proveedor elegido; DNS usa el proveedor configurado.', "No se envían estadísticas de uso. La sincronización y la transferencia de pestañas solo están disponibles en versiones oficiales de Blanc.", "La sincronización no está disponible en Ember Browser; el servicio solo admite versiones oficiales de Blanc."],
  fr: ['Afficher l’animation au lancement d’Ember Browser', 'Affiche une fois l’icône d’Ember Browser sur la première page de démarrage. Ignoré si les animations sont réduites.', 'Ember Browser n’envoie pas de statistiques d’utilisation.', 'Les mises à jour sont gérées par les paquets système. Les suggestions de recherche sont facultatives et modifiables dans les réglages.', 'Ember Browser utilise Chromium via Electron. Electron et Chromium sont mis à jour par les paquets système.', 'Ember Browser se connecte aux sites ouverts. Les recherches et suggestions activées vont au moteur choisi ; DNS utilise le fournisseur configuré.', "Aucune statistique d’utilisation n’est envoyée. La synchronisation et le transfert d’onglets sont réservés aux versions officielles de Blanc.", "La synchronisation est indisponible dans Ember Browser ; le service ne prend en charge que les versions officielles de Blanc."],
  it: ['Riproduci l’animazione quando apri Ember Browser', 'Mostra una volta l’icona di Ember Browser nella prima pagina iniziale. Saltata se il movimento è ridotto.', 'Ember Browser non invia statistiche di utilizzo.', 'Gli aggiornamenti sono gestiti dai pacchetti di sistema. I suggerimenti di ricerca sono facoltativi e modificabili nelle impostazioni.', 'Ember Browser usa Chromium tramite Electron. Electron e Chromium vengono aggiornati con i pacchetti di sistema.', 'Ember Browser si connette ai siti aperti. Ricerche e suggerimenti attivi vanno al provider scelto; DNS usa il provider configurato.', "Non vengono inviate statistiche di utilizzo. Sincronizzazione e trasferimento schede sono disponibili solo nelle versioni ufficiali di Blanc.", "La sincronizzazione non è disponibile in Ember Browser; il servizio supporta solo le versioni ufficiali di Blanc."],
  'pt-BR': ['Reproduzir a animação ao abrir o Ember Browser', 'Mostra o ícone do Ember Browser uma vez na primeira página inicial. É ignorada se o movimento reduzido estiver ativo.', 'O Ember Browser não envia estatísticas de uso.', 'Atualizações são gerenciadas pelos pacotes do sistema. Sugestões de pesquisa são opcionais e podem ser alteradas nas configurações.', 'O Ember Browser usa Chromium por meio do Electron. Electron e Chromium são atualizados pelos pacotes do sistema.', 'O Ember Browser se conecta aos sites abertos. Pesquisas e sugestões ativadas vão ao provedor escolhido; DNS usa o provedor configurado.', "Estatísticas de uso não são enviadas. Sincronização e transferência de abas estão disponíveis apenas nas versões oficiais do Blanc.", "A sincronização não está disponível no Ember Browser; o serviço aceita apenas versões oficiais do Blanc."],
};
const overrides = ['settings.general.launchSunrise.label', 'settings.general.launchSunrise.hint',
  'settings.privacy.usagePing.hint', 'onboarding.privacy.body',
  'settings.help.blancUsesChromiumThrough', 'settings.help.blancConnectsToWebsites',
  'settings.help.enabledUsageMeasurementGoes', 'settings.sync.off.body'];
for (const [locale, values] of Object.entries(languages)) {
  const file = path.join(root, 'copy/messages', `${locale}.json`);
  const catalog = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (locale === 'en') {
    catalog['webapp.menu.navigation'] = {
      message: 'Navigation',
      note: "Navigation menu in web app mode.",
    };
    catalog['webapp.menu.address'] = {
      message: 'Open address',
      note: "Command to focus the address field in web app mode.",
    };
    catalog['webapp.menu.openInBrowser'] = {
      message: 'Open in browser',
      note: "Command to open the current page in the default browser.",
    };
    catalog['webapp.secondLaunch.message'] = {
      message: 'This web app is already running',
      note: "Title of the notice when a running web app has a new address.",
    };
    catalog['webapp.secondLaunch.detail'] = {
      message: 'Close it and open it again to use the updated address.',
      note: "Instruction to relaunch a running web app at its new address.",
    };
    catalog['update.netbsd.message'] = {
      message: 'Updates are managed by the system package manager.',
      note: 'Title of the manual update dialog on NetBSD.',
    };
    catalog['update.netbsd.detail'] = {
      message: 'Use the system package manager to check for and install updates.',
      note: 'Instruction in the manual update dialog on NetBSD.',
    };
  }
  for (const key of keys) {
    if (typeof catalog[key]?.message === 'string') catalog[key].message = catalog[key].message.replaceAll('Blanc', 'Ember Browser');
  }
  for (let i = 0; i < overrides.length; i++) {
    if (!catalog[overrides[i]]) throw Error(`missing ${locale}/${overrides[i]}`);
    catalog[overrides[i]].message = values[i];
  }
  fs.writeFileSync(file, JSON.stringify(catalog, null, 2) + '\n');
}
const { loadCatalog, runAck, runBuild } = await import(pathToFileURL(path.join(root, 'copy/lib/cli.mjs')));
const { catalogReport } = await import(pathToFileURL(path.join(root, 'copy/lib/catalog.mjs')));
for (const locale of Object.keys(languages).filter(code => code !== 'en')) runAck(root, locale, [...new Set([...keys, ...overrides])]);

// The Ports catalog uses the branded English messages as its source.
const { en, glossary, translations: { ru } } = loadCatalog(root);
// Product names, literal codes, and placeholder-only labels can match English.
const invariantRussianKeys = [
  'app.title', 'arcImport.entry.title', 'ios.settings.blocker', 'settings.patron.title', 'settings.nav.patron',
  'settings.general.tabLayout.island', 'settings.sync.devices.platform.win32',
  'settings.sync.devices.platform.linux', 'settings.sync.devices.platform.ios',
  'reader.inter', 'reader.mono', 'newtab.clock.font.instrument', 'newtab.clock.font.inter',
  'newtab.clock.font.condensed', 'newtab.clock.font.flex',
  'about.chromium', 'key.ctrl', 'key.shift', 'key.alt', 'key.escape', 'key.return',
  'spaces.picker.hex', 'settings.general.miniWindow.shortcut.altCmdN',
  'settings.linkRoutes.domainPlaceholder', 'settings.linkRoutes.containsPlaceholder',
  'ios.settings.site',
  'downloads.meta', 'favorites.import.fromSource', 'glance.picker.optionLabel',
  'mahjong.setup.dailyDescription', 'mahjong.win.rules', 'newtab.version',
  'rail.tab.withStates', 'result.tag.space', 'row.actionLabel', 'settings.blockingStatus.phase',
  'settings.linkRoutes.destinationSpace',
];
const russianGlossary = { ...glossary,
  sameAsSource: { ...glossary.sameAsSource, ru: invariantRussianKeys } };
const russian = catalogReport({ en, glossary: russianGlossary, translations: { ru } }).locales.ru;
const errors = [...russian.invalid,
  ...russian.missing.map(key => `${key}: missing Russian translation`),
  ...russian.stale.map(key => `${key}: stale Russian translation`),
  ...russian.orphans.map(key => `${key}: missing from English`)];
if (russian.status !== 'selectable' || errors.length) {
  throw Error(`Invalid Russian interface catalog:\n${errors.join('\n')}`);
}
runBuild(root);
console.log('Generated derivative interface catalogs from upstream sources.');
