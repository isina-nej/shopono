frappe.pages["shopono-platform"].on_page_load = function(wrapper) {
    const page = frappe.ui.make_app_page({parent: wrapper, title: __("Shopono Super Admin"), single_column: true});
    const body = $("<div>").appendTo(page.main);
    const call = (method, args={}) => frappe.call({method: "commerce_platform.api."+method, args,
        type: method === "overview" ? "GET" : "POST", freeze: method !== "overview"});
    async function refresh() {
        const {message} = await call("overview");
        body.empty();
        $("<p>").addClass("text-muted").text(__("Provisioning is performed by a local operator. Provisioned does not mean production-ready.")).appendTo(body);
        const metrics = $("<div>").addClass("row mb-4").appendTo(body);
        for (const [status, count] of Object.entries(message.counts)) {
            const col = $("<div>").addClass("col-sm-3 mb-2").appendTo(metrics);
            const card = $("<div>").addClass("border rounded p-3").appendTo(col);
            $("<div>").addClass("text-muted").text(__(status)).appendTo(card);
            $("<h3>").text(count).appendTo(card);
        }
        const links = $("<div>").addClass("mb-4").appendTo(body);
        for (const dt of ["Shopono Tenant", "Shopono Provisioning Job", "Shopono Audit Event"]) {
            $("<button>").addClass("btn btn-default btn-sm mr-2").text(__(dt)).on("click", () => frappe.set_route("List", dt)).appendTo(links);
        }
        $("<h4>").text(__("Recent provisioning jobs")).appendTo(body);
        const table = $("<table>").addClass("table table-bordered").appendTo(body);
        const header = $("<tr>").appendTo($("<thead>").appendTo(table));
        for (const title of ["Store", "Status", "Attempt", "Action"]) $("<th>").text(__(title)).appendTo(header);
        const tbody = $("<tbody>").appendTo(table);
        for (const job of message.jobs) {
            const tr = $("<tr>").appendTo(tbody);
            $("<td>").text(job.tenant).appendTo(tr);
            $("<td>").text(job.status).appendTo(tr);
            $("<td>").text(job.attempt).appendTo(tr);
            const actions = $("<td>").appendTo(tr);
            $("<button>").addClass("btn btn-default btn-xs").text(__("Details")).on("click", () => frappe.set_route("Form","Shopono Provisioning Job",job.name)).appendTo(actions);
            if (job.status === "Failed" && (frappe.user.has_role("Shopono Platform Owner") || frappe.session.user === "Administrator")) {
                $("<button>").addClass("btn btn-default btn-xs ml-2").text(__("Retry")).on("click", async () => {await call("retry",{job:job.name}); await refresh();}).appendTo(actions);
            }
        }
    }
    page.set_primary_action(__("Request store"), () => {
        const dialog = new frappe.ui.Dialog({
            title: __("Request a new store"),
            fields: [{fieldname:"display_name", label:__("Store name"), fieldtype:"Data",reqd:1},
                     {fieldname:"slug",label:__("Store slug"),fieldtype:"Data",reqd:1,description:__("Lowercase letters, digits and hyphens. Creates slug.localhost.")}],
            primary_action_label: __("Queue request"),
            primary_action: async values => {await call("request_store",values);dialog.hide();await refresh();}
        });
        dialog.show();
    });
    page.set_secondary_action(__("Refresh"), refresh);
    wrapper.shopono_refresh = refresh;
    refresh();
};
frappe.pages["shopono-platform"].on_page_show = function(wrapper) {
    if (wrapper.shopono_refresh) wrapper.shopono_refresh();
};
