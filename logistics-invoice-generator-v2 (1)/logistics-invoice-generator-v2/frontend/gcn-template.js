/**
 * gcn-template.js  —  Dynamic Template Engine
 * ─────────────────────────────────────────────────────────────────
 * Fills the GCN document (embedded in index.html with <span id="">
 * placeholders) using a plain data object.
 *
 * Public API:
 *   renderTemplate(data)  — fill the live preview with form data
 *   buildDataFromForm()   — read the form and return a mapped object
 * ─────────────────────────────────────────────────────────────────
 */

/* ── HELPER: set innerHTML with \n → <br> support ── */
function setText(id, value) {
    const el = document.getElementById(id);
    if (!el) return;
    el.innerHTML = String(value || '').replace(/\n/g, '<br>');
}

/* ── HELPER: set a DOM attribute directly ── */
function setAttr(id, attr, value) {
    const el = document.getElementById(id);
    if (el) el[attr] = value || '';
}

/* ──────────────────────────────────────────────────────────────
   renderTemplate(data)
────────────────────────────────────────────────────────────── */
function renderTemplate(data) {

    /* — Company — */
    setAttr('companyLogo',    'src', data.logo);
    setAttr('companyLogo',    'alt', data.companyName || 'Company Logo');
    setText('companyName',    data.companyName);
    setText('companyAddress', data.companyAddress);
    setText('companyGstin',   data.companyGstin);

    /* — Header IDs — */
    setText('gcnNumber',          data.gcnNumber);
    setText('barcodeNumber',      data.gcnNumber);
    setText('bookingId',          data.bookingId);
    setText('orderId',            data.orderId);
    setText('shippingDate',       data.shippingDate);

    /* — Route — */
    setText('customerName',       data.customerName);
    setText('originGateway',      data.originGateway);
    setText('destinationGateway', data.destinationGateway);
    setText('serviceType',        data.serviceType);
    setText('origin',             data.origin);
    setText('destination',        data.destination);
    setText('customerDoc',        data.customerDoc);

    /* — Consignor — */
    setText('consignorGstin',    data.consignorGstin);
    setText('consignorName',     data.consignorName);
    setText('consignorAddress',  data.consignorAddress);
    setText('consignorDispatch', data.consignorDispatch);

    /* — Consignee — */
    setText('consigneeGstin',   data.consigneeGstin);
    setText('consigneeName',    data.consigneeName);
    setText('consigneeAddress', data.consigneeAddress);
    setText('consigneeMobile',  data.consigneeMobile);
    setText('consigneeShipTo',  data.consigneeShipTo);

    /* — Invoice — */
    setText('invoiceNo',   data.invoiceNo);
    setText('invoiceDate', data.invoiceDate);
    setText('ewaybill',    data.ewaybill);
    setText('totalValue',  data.totalValue);

    /* — Goods — */
    const gDesc = document.getElementById('goodsDescription');
    if (gDesc) gDesc.innerHTML = data.goodsDescription ? String(data.goodsDescription) : '&nbsp;';
    setText('quantity', data.quantity);
    setText('packages', data.packages);

    /* — Freight — */
    setText('transitRisk',  data.transitRisk);
    setText('freightMode',  data.freightMode);
    setText('vas',          data.vas);

    /* — Weights — */
    setText('actualWeight',     data.actualWeight);
    setText('volumetricWeight', data.volumetricWeight);
    setText('chargedWeight',    data.chargedWeight);

    /* — LBH — dynamic loop — */
    const lbhEl = document.getElementById('lbhList');
    if (lbhEl) {
        if (Array.isArray(data.lbhEntries) && data.lbhEntries.length) {
            lbhEl.innerHTML = data.lbhEntries
                .map(row => `${row.dims} | ${row.pkgs} | ${row.vwt},`)
                .join('<br>');
        } else {
            lbhEl.innerHTML = '';
        }
    }
    setText('lbhTotalPkgs', data.lbhTotalPkgs);
    setText('lbhTotalVwt',  data.lbhTotalVwt);

    /* — Remarks & Signatories — */
    setText('specialRemarks',   data.specialRemarks);
    setText('declarationName',  data.consignorName);
    setText('termsCompanyName', data.customerName);

    /* — Footer — */
    setText('generatedBy', data.generatedBy);
}


/* ──────────────────────────────────────────────────────────────
   buildDataFromForm()
   Reads form inputs → maps to renderTemplate() shape.
   Parses goods_dimensions textarea → lbhEntries array.
────────────────────────────────────────────────────────────── */
function buildDataFromForm() {
    const f = id => (document.getElementById(id) || {}).value || '';

    /* — Parse LBH textarea — */
    const rawDims    = f('goodsDimensions');
    const lbhEntries = [];
    let   lbhTotalPkgs = '';
    let   lbhTotalVwt  = '';

    rawDims.split('\n').forEach(line => {
        const clean = line.trim().replace(/,\s*$/, '');
        if (!clean) return;
        const totalMatch = clean.match(/^Total:\s*([\d.]+)\s*\|\s*([\d.]+)/i);
        if (totalMatch) {
            lbhTotalPkgs = totalMatch[1];
            lbhTotalVwt  = totalMatch[2];
            return;
        }
        const parts = clean.split('|').map(s => s.trim());
        if (parts.length >= 3) {
            lbhEntries.push({ dims: parts[0], pkgs: parts[1], vwt: parts[2] });
        }
    });

    /* — Date formatter YYYY-MM-DD → DD-MM-YYYY — */
    function fmtDate(val) {
        if (!val) return '';
        const [y, m, d] = val.split('-');
        return (y && m && d) ? `${d}-${m}-${y}` : val;
    }

    /* — Footer generated-by line — */
    const now     = new Date();
    const genTime = now.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: true }).toUpperCase();
    const genDate = fmtDate(f('shippingDate')) || `${String(now.getDate()).padStart(2,'0')}-${String(now.getMonth()+1).padStart(2,'0')}-${now.getFullYear()}`;
    const genBy   = f('generatedBy');

    return {
        logo:                window._currentLogoSrc || '',
        companyName:         f('companyName'),
        companyAddress:      f('companyAddress'),
        companyGstin:        f('companyGstin'),
        gcnNumber:           f('bookingId'),
        bookingId:           f('bookingId'),
        orderId:             f('orderId'),
        shippingDate:        fmtDate(f('shippingDate')),
        customerName:        f('customerName'),
        originGateway:       f('originGateway'),
        destinationGateway:  f('destinationGateway'),
        serviceType:         f('serviceType'),
        origin:              f('origin'),
        destination:         f('destination'),
        customerDoc:         f('customerDoc'),
        consignorGstin:      f('consignorGstin'),
        consignorName:       f('consignorName'),
        consignorAddress:    f('consignorAddress'),
        consignorDispatch:   f('consignorDispatch'),
        consigneeGstin:      f('consigneeGstin'),
        consigneeName:       f('consigneeName'),
        consigneeAddress:    f('consigneeAddress'),
        consigneeMobile:     f('consigneeMobile'),
        consigneeShipTo:     f('consigneeShipTo'),
        invoiceNo:           f('invoiceNo'),
        invoiceDate:         fmtDate(f('invoiceDate')),
        ewaybill:            f('ewaybill'),
        totalValue:          f('totalValue'),
        goodsDescription:    f('goodsDescription'),
        quantity:            f('quantity'),
        packages:            f('packages'),
        transitRisk:         f('riskType'),
        freightMode:         f('freightMode'),
        vas:                 f('vas'),
        actualWeight:        f('actualWeight'),
        volumetricWeight:    f('volumetricWeight'),
        chargedWeight:       f('chargedWeight'),
        lbhEntries,
        lbhTotalPkgs,
        lbhTotalVwt,
        specialRemarks:      f('remarks'),
        generatedBy:         genBy ? `${genBy} | ${genDate} ${genTime}` : genDate,
    };
}

window.renderTemplate    = renderTemplate;
window.buildDataFromForm = buildDataFromForm;
