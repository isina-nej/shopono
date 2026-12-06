// Local filtering of the existing permission-filtered records; no network or data writes.
(() => {
  const root = document.querySelector("[data-merchant-console]");
  if (!root) return;
  const box = root.querySelector("[data-sm-search-box]");
  const input = root.querySelector("[data-sm-search]");
  const status = root.querySelector("[data-sm-status]");
  if (!box || !input || !status) return;
  const lists = [...root.querySelectorAll("[data-sm-records]")];
  const rows = [...root.querySelectorAll("[data-sm-record]")];
  if (!rows.length) return;
  const normalize = value => value.normalize("NFKC").replace(/ي/g, "ی").replace(/ك/g, "ک").trim().toLocaleLowerCase("fa");
  const format = new Intl.NumberFormat("fa");
  function filter() {
    const query = normalize(input.value);
    let shown = 0;
    for (const list of lists) {
      const records = [...list.querySelectorAll("[data-sm-record]")];
      let matched = 0;
      for (const record of records) {
        const name = record.querySelector("[data-sm-name]");
        const visible = !query || normalize(name.textContent).includes(query);
        record.hidden = !visible;
        if (visible) matched++;
      }
      shown += matched;
      list.querySelector("[data-sm-no-match]").hidden = !query || !records.length || matched !== 0;
    }
    status.textContent = query ? format.format(shown) + " رکورد مطابق جستجو" : "";
  }
  input.addEventListener("input", filter);
  box.hidden = false;
})();
