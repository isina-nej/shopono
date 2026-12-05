# Explicit local development derivative. No merchant data or Site config copied.
FROM shopono/commerce:16.61.0-1
USER frappe
WORKDIR /home/frappe/frappe-bench
COPY --chown=frappe:0 pyproject.toml /home/frappe/frappe-bench/apps/commerce_merchant/pyproject.toml
COPY --chown=frappe:0 commerce_merchant /home/frappe/frappe-bench/apps/commerce_merchant/commerce_merchant
RUN python3 -m pip --python /home/frappe/frappe-bench/env/bin/python install --no-deps -e /home/frappe/frappe-bench/apps/commerce_merchant
