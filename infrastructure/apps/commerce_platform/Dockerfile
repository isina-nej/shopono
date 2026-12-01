# Reuse the already built development image; no merchant data is copied.
FROM shopono/shop-lab:fb328208
USER frappe
WORKDIR /home/frappe/frappe-bench
COPY --chown=frappe:0 pyproject.toml /home/frappe/frappe-bench/apps/commerce_platform/pyproject.toml
COPY --chown=frappe:0 commerce_platform /home/frappe/frappe-bench/apps/commerce_platform/commerce_platform
RUN python3 -m pip --python /home/frappe/frappe-bench/env/bin/python install --no-deps -e /home/frappe/frappe-bench/apps/commerce_platform
