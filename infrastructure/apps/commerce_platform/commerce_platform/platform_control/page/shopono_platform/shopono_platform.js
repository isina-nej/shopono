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
        for (const dt of ["Shopono Tenant", "Shopono Provisioning Job", "Shopono Audit Event", "Shopono Plan", "Shopono Theme Package"]) {
            $("<button>").addClass("btn btn-default btn-sm mr-2").text(__(dt)).on("click", () => frappe.set_route("List", dt)).appendTo(links);
        }
        if (frappe.user.has_role("Shopono Platform Owner") || frappe.session.user === "Administrator") {
            const forms = [
                ["Record merchant identity", "assign_merchant_identity", [
                    {fieldname:"tenant",label:"Provisioned store",fieldtype:"Link",options:"Shopono Tenant",reqd:1},
                    {fieldname:"email",label:"Owner email (identity only)",fieldtype:"Data",options:"Email",reqd:1}
                ]],
                ["Create draft plan", "create_draft_plan", [
                    {fieldname:"code",label:"Plan code",fieldtype:"Data",reqd:1},
                    {fieldname:"display_name",label:"Name",fieldtype:"Data",reqd:1},
                    {fieldname:"price_irr",label:"Price in IRR",fieldtype:"Data",reqd:1},
                    {fieldname:"interval",label:"Billing interval",fieldtype:"Select",options:"Monthly\nYearly",reqd:1},
                    {fieldname:"product_limit",label:"Proposed product limit",fieldtype:"Int",reqd:1},
                    {fieldname:"storage_mib",label:"Proposed storage MiB",fieldtype:"Int",reqd:1}
                ]],
                ["Register draft theme", "register_theme_draft", [
                    {fieldname:"code",label:"Theme code",fieldtype:"Data",reqd:1},
                    {fieldname:"version",label:"Version",fieldtype:"Data",reqd:1},
                    {fieldname:"display_name",label:"Name",fieldtype:"Data",reqd:1},
                    {fieldname:"engine",label:"Engine",fieldtype:"Select",options:"Webshop\nShop Lab",reqd:1},
                    {fieldname:"checksum",label:"Artifact SHA-256",fieldtype:"Data",reqd:1}
                ]]
            ];
            for (const [label, method, fields] of forms) {
                $("<button>").addClass("btn btn-default btn-sm mr-2").text(__(label)).on("click", () => {
                    const dialog = new frappe.ui.Dialog({title:__(label),fields,primary_action_label:__("Save"),primary_action:async values=>{
                        if(method==="create_draft_plan") {
                            if(!/^[0-9]{1,12}$/.test(String(values.price_irr))) {frappe.msgprint(__("Enter whole IRR"));return;}
                            values.price_irr=Number(values.price_irr);
                        }
                        await call(method,values);dialog.hide();await refresh();
                    }});
                    dialog.show();
                }).appendTo(links);
            }
        }
        const draftSummary = $("<p>").addClass("text-muted").appendTo(body);
        draftSummary.text(__("Draft plans") + ": " + message.draft_counts.plans + " | " +
                          __("Draft themes") + ": " + message.draft_counts.themes);
        $("<h4>").text(__("Store onboarding")).appendTo(body);
        $("<p>").addClass("text-muted").text(__("Owner identity is a reservation, not an activated merchant account.")).appendTo(body);
        const stores = $("<table>").addClass("table table-bordered").appendTo(body);
        const storeHeader = $("<tr>").appendTo($("<thead>").appendTo(stores));
        for (const title of ["Store", "Site", "Provisioning status", "Owner identity"]) $("<th>").text(__(title)).appendTo(storeHeader);
        const storeRows = $("<tbody>").appendTo(stores);
        for (const store of message.onboarding) {
            const row = $("<tr>").appendTo(storeRows);
            $("<td>").text(store.display_name).appendTo(row);
            $("<td>").text(store.tenant).appendTo(row);
            $("<td>").text(__(store.status)).appendTo(row);
            $("<td>").text(store.identity_recorded ? __("Recorded (not a login)") : __("Not recorded")).appendTo(row);
        }
        if (!message.onboarding.length) $("<p>").addClass("text-muted").text(__("No store requests yet.")).appendTo(body);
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
