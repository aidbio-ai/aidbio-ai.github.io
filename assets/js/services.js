/* Service selection stays local; visitors review and send their own email. */
(function () {
  'use strict';
  var service = null;
  var area = null;
  var output = document.getElementById('quoteSelection');
  var email = document.getElementById('quoteEmail');
  if (!email) return;
  function update() {
    var pt = document.documentElement.lang === 'pt-BR';
    var copy = window.AIDBIO_STRINGS[pt ? 'pt' : 'en'];
    var name = service ? copy['service.' + service + '.name'] : '';
    var areaName = area ? copy['pricing.' + area] : '';
    var selection = [name, areaName].filter(Boolean).join(' · ');
    output.hidden = !selection;
    output.textContent = selection;
    var lines = pt ? ['Serviço: ' + selection, '', 'Objetivo da pesquisa:', 'Delineamento do estudo e dados disponíveis:', 'Entrega esperada:', 'Prazo:'] : ['Service: ' + selection, '', 'Research objective:', 'Study design and available inputs:', 'Expected deliverable:', 'Timeline:'];
    if (!area || area === 'field') lines.push('', pt ? 'Campo — locais, safras, desfechos e dados climáticos ou de sensores:' : 'Field — sites, seasons, outcomes and weather or sensor data:');
    if (!area || area === 'lab') lines.push('', pt ? 'Laboratório — organismo, número de amostras e formato dos dados:' : 'Laboratory — organism, sample count and input format:');
    email.href = 'mailto:contact@aidbio.org?subject=' + encodeURIComponent((pt ? 'Pedido de orçamento — ' : 'Quote request — ') + (name || areaName || 'AidBio')) + '&body=' + encodeURIComponent(lines.join('\n'));
  }
  document.querySelectorAll('[data-quote-area]').forEach(function (link) {
    link.addEventListener('click', function (event) {
      event.preventDefault();
      service = link.getAttribute('data-quote-service');
      area = link.getAttribute('data-quote-area');
      update();
      location.hash = 'contact';
      email.focus({ preventScroll: true });
    });
  });
  document.addEventListener('aidbio:language', update);
  update();
})();
