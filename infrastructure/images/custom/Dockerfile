ARG BASE_IMAGE=frappe/erpnext:version-16
FROM ${BASE_IMAGE}

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

USER frappe
WORKDIR /home/frappe/frappe-bench
COPY apps.json /tmp/shopono-apps.json
RUN bench setup requirements --dev || true \
    && bench get-app --branch version-16 webshop https://github.com/frappe/webshop \
    && bench get-app --branch version-16 payments https://github.com/frappe/payments \
    && bench get-app builder https://github.com/frappe/builder
