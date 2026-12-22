(() => {
  'use strict';
  const key = 'clinical-trial-finder.saved-searches.v1';
  const form = document.querySelector('#search-form');
  const section = document.querySelector('#saved-searches');
  const list = section.querySelector('ul');
  const message = section.querySelector('[role="status"]');
  const nameInput = document.querySelector('#search-name');
  let searches = [];
  const fields = ['condition', 'intervention', 'location', 'limit', 'status'];
  function valid(item) {
    return item && typeof item.name === 'string' && item.name.trim().length > 0 && item.name.length <= 80 &&
      Array.isArray(item.params) && item.params.length <= 8 && item.params.every(pair =>
        Array.isArray(pair) && pair.length === 2 && fields.includes(pair[0]) && typeof pair[1] === 'string' && pair[1].length <= 2000);
  }
  function persist(next) {
    try { localStorage.setItem(key, JSON.stringify(next)); searches = next; render(); return true; }
    catch { message.textContent = 'Could not save changes. Browser storage may be full or disabled.'; return false; }
  }
  function render() {
    list.replaceChildren();
    for (const item of searches) {
      const row = document.createElement('li');
      const link = document.createElement('a');
      link.textContent = item.name;
      link.href = form.action + '?' + new URLSearchParams(item.params).toString();
      const remove = document.createElement('button');
      remove.type = 'button'; remove.textContent = 'Delete';
      remove.setAttribute('aria-label', 'Delete saved search ' + item.name);
      remove.addEventListener('click', () => {
        if (persist(searches.filter(entry => entry.name !== item.name))) {
          message.textContent = 'Deleted ' + item.name + '.';
          nameInput.focus();
        }
      });
      row.append(link, document.createTextNode(' '), remove); list.append(row);
    }
  }
  section.hidden = false;
  try {
    const stored = JSON.parse(localStorage.getItem(key) || '[]');
    if (!Array.isArray(stored) || stored.length > 20 || !stored.every(valid)) throw new Error('Invalid saved data');
    searches = stored; render();
    if (!searches.length) message.textContent = 'No saved searches yet.';
  } catch { message.textContent = 'Saved searches could not be loaded. Saving a search will start a new list.'; }
  document.querySelector('#save-search').addEventListener('click', () => {
    if (!form.reportValidity()) return;
    const name = nameInput.value.trim();
    if (!name || name.length > 80) { message.textContent = 'Enter a search name (1–80 characters).'; nameInput.focus(); return; }
    if (searches.some(item => item.name === name)) { message.textContent = 'That name already exists. Choose another name or delete the existing search.'; return; }
    if (searches.length >= 20) { message.textContent = 'You can save up to 20 searches. Delete one to make room.'; return; }
    const params = [...new FormData(form)].filter(([field]) => fields.includes(field));
    if (!params.some(([field, value]) => field !== 'limit' && value.trim())) { message.textContent = 'Enter a search filter before saving.'; return; }
    if (!valid({name, params})) { message.textContent = 'Search filters must be at most 2,000 characters.'; return; }
    if (persist([...searches, {name, params}])) { message.textContent = 'Saved ' + name + '.'; nameInput.value = ''; }
  });
})();
