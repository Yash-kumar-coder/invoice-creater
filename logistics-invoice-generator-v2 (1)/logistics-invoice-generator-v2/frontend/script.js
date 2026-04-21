/* ─────────────────────────────────────────────────────────────────
   script.js  —  GCN Generator Controller
   Delegates all template rendering to gcn-template.js:
     · buildDataFromForm() reads the form → returns a data object
     · renderTemplate(data) fills the <span id=""> placeholders
   ───────────────────────────────────────────────────────────────── */

const form              = document.getElementById('gcnForm');
const generateBtn       = document.getElementById('generateBtn');
const saveLocalBtn      = document.getElementById('saveLocalBtn');
const resetFormBtn      = document.getElementById('resetFormBtn');
const savedInvoicesList = document.getElementById('savedInvoicesList');
const printPreviewBtn   = document.getElementById('printPreviewBtn');

let savedInvoices = JSON.parse(localStorage.getItem('gcn_invoices') || '[]');

// ── Logo reader: stores base64 on window._currentLogoSrc ──────────
document.getElementById('companyLogo').addEventListener('change', function () {
    const file = this.files[0];
    if (!file) { window._currentLogoSrc = null; updatePreview(); return; }
    const reader = new FileReader();
    reader.onload = e => { window._currentLogoSrc = e.target.result; updatePreview(); };
    reader.readAsDataURL(file);
});

// ── updatePreview: build data from form → fill span IDs ───────────
function updatePreview() {
    renderTemplate(buildDataFromForm());
}

// ── Print preview: open the current live GCN in a new tab ─────────
if (printPreviewBtn) {
    printPreviewBtn.addEventListener('click', () => {
        // Collect the full GCN document HTML + inline styles from the page
        const gcnHTML  = document.getElementById('gcnLivePreview').innerHTML;
        const allCSS   = [...document.styleSheets]
            .map(s => { try { return [...s.cssRules].map(r => r.cssText).join('\n'); } catch(e){ return ''; } })
            .join('\n');

        const win = window.open('', '_blank', 'width=920,height=760');
        win.document.write(`<!DOCTYPE html><html><head>
            <meta charset="UTF-8">
            <title>GCN Print Preview</title>
            <style>
                *{margin:0;padding:0;box-sizing:border-box}
                body{background:#645858;font-family:Arial,Helvetica,sans-serif;font-size:11px;color:#111;display:flex;flex-direction:column;align-items:center;padding:20px}
                ${allCSS}
            </style>
        </head><body>${gcnHTML}</body></html>`);
        win.document.close();
        win.focus();
        setTimeout(() => win.print(), 600);
    });
}

// ── getFormData: returns snake_case object for the PDF API ─────────
function getFormData() {
    return {
        company_logo:        document.getElementById('companyLogo').files[0] || null,
        company_name:        document.getElementById('companyName').value,
        company_address:     document.getElementById('companyAddress').value,
        company_gstin:       document.getElementById('companyGstin').value,
        generated_by:        document.getElementById('generatedBy').value,
        booking_id:          document.getElementById('bookingId').value,
        order_id:            document.getElementById('orderId').value,
        shipping_date:       document.getElementById('shippingDate').value,
        customer_name:       document.getElementById('customerName').value,
        service_type:        document.getElementById('serviceType').value,
        origin_gateway:      document.getElementById('originGateway').value,
        origin:              document.getElementById('origin').value,
        destination_gateway: document.getElementById('destinationGateway').value,
        destination:         document.getElementById('destination').value,
        customer_doc:        document.getElementById('customerDoc').value,
        consignor_gstin:     document.getElementById('consignorGstin').value,
        consignor_name:      document.getElementById('consignorName').value,
        consignor_address:   document.getElementById('consignorAddress').value,
        consignor_dispatch:  document.getElementById('consignorDispatch').value,
        consignee_gstin:     document.getElementById('consigneeGstin').value,
        consignee_name:      document.getElementById('consigneeName').value,
        consignee_address:   document.getElementById('consigneeAddress').value,
        consignee_mobile:    document.getElementById('consigneeMobile').value,
        consignee_ship_to:   document.getElementById('consigneeShipTo').value,
        invoice_no:          document.getElementById('invoiceNo').value,
        invoice_date:        document.getElementById('invoiceDate').value,
        ewaybill:            document.getElementById('ewaybill').value,
        total_value:         document.getElementById('totalValue').value,
        goods_description:   document.getElementById('goodsDescription').value,
        goods_dimensions:    document.getElementById('goodsDimensions').value,
        quantity:            document.getElementById('quantity').value,
        packages:            document.getElementById('packages').value,
        risk_type:           document.getElementById('riskType').value,
        freight_mode:        document.getElementById('freightMode').value,
        actual_weight:       document.getElementById('actualWeight').value,
        volumetric_weight:   document.getElementById('volumetricWeight').value,
        charged_weight:      document.getElementById('chargedWeight').value,
        vas:                 document.getElementById('vas').value,
        remarks:             document.getElementById('remarks').value,
    };
}

// ── Validation ─────────────────────────────────────────────────────
function validateForm(d) {
    if (!d.booking_id || !d.order_id || !d.consignor_name || !d.consignee_name) {
        alert('Please fill: Booking ID, Order ID, Consignor Name, Consignee Name');
        return false;
    }
    return true;
}

// ── Generate PDF via Flask backend ────────────────────────────────
async function generatePDF() {
    const d = getFormData();
    if (!validateForm(d)) return;

    const fd = new FormData();
    for (let k in d) {
        if (d[k] !== undefined && d[k] !== null) fd.append(k, d[k]);
    }

    generateBtn.disabled    = true;
    generateBtn.textContent = 'Generating...';

    try {
        const res = await fetch('/api/generate-pdf', { method: 'POST', body: fd });
        if (res.ok) {
            const blob = await res.blob();
            const url  = URL.createObjectURL(blob);
            const a    = Object.assign(document.createElement('a'),
                            { href: url, download: `GCN_${d.booking_id}.pdf` });
            document.body.appendChild(a); a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            alert('✅ PDF generated!');
        } else {
            const err = await res.json();
            alert('Error: ' + (err.error || 'Failed'));
        }
    } catch (e) {
        alert('Error connecting to server. Run: python run.py');
    } finally {
        generateBtn.disabled    = false;
        generateBtn.textContent = '📄 Generate PDF';
    }
}

// ── Save draft to localStorage ────────────────────────────────────
function saveDraft() {
    const d = getFormData();
    const rec = {
        id: Date.now(), timestamp: new Date().toLocaleString(),
        booking_id: d.booking_id, order_id: d.order_id,
        consignor_name: d.consignor_name, consignee_name: d.consignee_name,
        total_value: d.total_value, formData: d
    };
    savedInvoices.unshift(rec);
    if (savedInvoices.length > 20) savedInvoices.pop();
    localStorage.setItem('gcn_invoices', JSON.stringify(savedInvoices));
    loadSavedInvoices();
    alert('Draft saved!');
}

// ── Render saved drafts list ───────────────────────────────────────
function loadSavedInvoices() {
    if (!savedInvoicesList) return;
    savedInvoicesList.innerHTML = '';
    if (!savedInvoices.length) {
        savedInvoicesList.innerHTML = '<p>No saved drafts</p>'; return;
    }
    savedInvoices.forEach(inv => {
        const div = document.createElement('div');
        div.className = 'invoice-item';
        div.innerHTML = `
            <div>
                <strong>${inv.booking_id}</strong><br>
                <small>${inv.consignor_name} → ${inv.consignee_name}</small><br>
                <small>${inv.timestamp}</small>
            </div>
            <button class="delete-invoice" data-id="${inv.id}">Delete</button>`;
        div.querySelector('.delete-invoice').addEventListener('click', e => {
            e.stopPropagation();
            savedInvoices = savedInvoices.filter(i => i.id !== inv.id);
            localStorage.setItem('gcn_invoices', JSON.stringify(savedInvoices));
            loadSavedInvoices();
        });
        div.addEventListener('click', () => loadToForm(inv.formData));
        savedInvoicesList.appendChild(div);
    });
}

// ── Load a saved draft back into the form ─────────────────────────
function loadToForm(d) {
    const map = {
        companyName: d.company_name, companyAddress: d.company_address,
        companyGstin: d.company_gstin, generatedBy: d.generated_by,
        bookingId: d.booking_id, orderId: d.order_id,
        shippingDate: d.shipping_date, customerName: d.customer_name,
        serviceType: d.service_type, originGateway: d.origin_gateway,
        origin: d.origin, destinationGateway: d.destination_gateway,
        destination: d.destination, customerDoc: d.customer_doc,
        consignorGstin: d.consignor_gstin, consignorName: d.consignor_name,
        consignorAddress: d.consignor_address, consignorDispatch: d.consignor_dispatch,
        consigneeGstin: d.consignee_gstin, consigneeName: d.consignee_name,
        consigneeAddress: d.consignee_address, consigneeMobile: d.consignee_mobile,
        consigneeShipTo: d.consignee_ship_to, invoiceNo: d.invoice_no,
        invoiceDate: d.invoice_date, ewaybill: d.ewaybill,
        totalValue: d.total_value, goodsDescription: d.goods_description,
        goodsDimensions: d.goods_dimensions, quantity: d.quantity,
        packages: d.packages, riskType: d.risk_type,
        freightMode: d.freight_mode, actualWeight: d.actual_weight,
        volumetricWeight: d.volumetric_weight, chargedWeight: d.charged_weight,
        vas: d.vas, remarks: d.remarks,
    };
    for (let id in map) {
        const el = document.getElementById(id);
        if (el && map[id] !== undefined) el.value = map[id] || '';
    }
    updatePreview();
    alert('Draft loaded!');
}

// ── Reset form ────────────────────────────────────────────────────
function resetForm() {
    if (!confirm('Reset all fields?')) return;
    form.reset();
    window._currentLogoSrc = null;
    updatePreview();
}

// ── Wire up all listeners ─────────────────────────────────────────
form.querySelectorAll('input, textarea, select')
    .forEach(el => el.addEventListener('input', updatePreview));

generateBtn.addEventListener('click', generatePDF);
saveLocalBtn.addEventListener('click', saveDraft);
resetFormBtn.addEventListener('click', resetForm);

// ── Initial render on page load ───────────────────────────────────
updatePreview();
loadSavedInvoices();
