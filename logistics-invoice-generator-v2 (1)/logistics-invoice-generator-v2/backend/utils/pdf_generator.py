from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
import barcode
from barcode.writer import ImageWriter
from PIL import Image as PILImage

NAVY  = colors.HexColor('#1a237e')
GOLD  = colors.HexColor('#fdd835')
BLACK = colors.black
WHITE = colors.white

def mk_barcode(code):
    try:
        bc = barcode.get_barcode_class('code128')(str(code), writer=ImageWriter())
        raw = BytesIO()
        bc.write(raw, options={'write_text': True, 'dpi': 200, 'quiet_zone': 2,
                               'font_size': 8, 'text_distance': 3})
        raw.seek(0)
        pil = PILImage.open(raw)
        out = BytesIO()
        pil.save(out, 'PNG')
        out.seek(0)
        return out
    except Exception as e:
        print(f"Barcode error: {e}")
        return None

def p(text, sty):
    return Paragraph(str(text) if text else '', sty)

def _styles():
    base = getSampleStyleSheet()['Normal']
    def mk(name, **kw):
        return ParagraphStyle(name, parent=base, **kw)
    return {
        'n8':   mk('n8',   fontSize=8,  leading=10),
        'n7':   mk('n7',   fontSize=7,  leading=9),
        'n8b':  mk('n8b',  fontSize=8,  leading=10, fontName='Helvetica-Bold'),
        'n7b':  mk('n7b',  fontSize=7,  leading=9,  fontName='Helvetica-Bold'),
        'n8c':  mk('n8c',  fontSize=8,  leading=10, alignment=TA_CENTER),
        'n8bc': mk('n8bc', fontSize=8,  leading=10, fontName='Helvetica-Bold', alignment=TA_CENTER),
        'n9bc': mk('n9bc', fontSize=9,  leading=11, fontName='Helvetica-Bold', alignment=TA_CENTER),
        'n8bw': mk('n8bw', fontSize=8,  leading=10, fontName='Helvetica-Bold',
                   textColor=WHITE, alignment=TA_CENTER),
        'ttl':  mk('ttl',  fontSize=11, leading=13, fontName='Helvetica-Bold',
                   alignment=TA_CENTER),
        'ft':   mk('ft',   fontSize=7,  leading=9,  alignment=TA_CENTER),
        'ftb':  mk('ftb',  fontSize=7,  leading=9,  fontName='Helvetica-Bold'),
    }

def generate_gcn_pdf(data, logo_bytes=None):
    buf  = BytesIO()
    LM = RM = 0.38 * inch
    TM = BM = 0.35 * inch
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=LM, rightMargin=RM,
                            topMargin=TM, bottomMargin=BM)
    S = _styles()
    W     = A4[0] - LM - RM
    HALF  = W / 2.0
    THIRD = W / 3.0
    story = []

    # ── 1. HEADER ────────────────────────────────────────────────────────
    LEFT_W  = 1.90 * inch
    RIGHT_W = W - LEFT_W

    lc = []
    if logo_bytes:
        try:
            logo_bytes.seek(0)
            lc.append(Image(logo_bytes, width=0.95*inch, height=0.95*inch))
            lc.append(Spacer(1, 3))
        except Exception as e:
            print(f"Logo error: {e}")

    lc += [
        p(f'<b>{data.get("company_name","")}</b>', S['n8b']),
        Spacer(1, 2),
        p(data.get('company_address', ''), S['n7']),
        Spacer(1, 4),
        p('<b>GSTIN :</b>', S['n7b']),
        p(data.get('company_gstin', ''), S['n7']),
    ]

    booking_id = data.get('booking_id', '')
    order_id   = data.get('order_id', '')

    bc_img = mk_barcode(order_id or booking_id)
    bc_el  = Image(bc_img, width=3.4*inch, height=0.60*inch) if bc_img else \
             p(order_id or booking_id, S['n8c'])

    C = [0.90*inch, 1.00*inch, 0.80*inch, 1.00*inch, 1.00*inch,
         RIGHT_W - 4.70*inch]

    def row6(l1, v1, l2, v2, l3, v3):
        return [p(f'<b>{l1}</b>', S['n7']), p(v1, S['n7']),
                p(f'<b>{l2}</b>', S['n7']), p(v2, S['n7']),
                p(f'<b>{l3}</b>', S['n7']), p(v3, S['n7'])]

    sg = Table([
        row6('Booking ID:',    booking_id,
             'Order ID:',      order_id,
             'Shipping Date:', data.get('shipping_date', '')),
        row6('Customer Name:',       data.get('customer_name', ''),
             'Origin Gateway:',      data.get('origin_gateway', ''),
             'Destination Gateway:', data.get('destination_gateway', '')),
        row6('Type of Service:', data.get('service_type', ''),
             'Origin:',          data.get('origin', ''),
             'Destination:',     data.get('destination', '')),
        [p('<b>Customer DOC/LR/PO/ASN:</b>', S['n7']),
         p(data.get('customer_doc', ''), S['n7']),
         '', '', '', ''],
    ], colWidths=C)
    sg.setStyle(TableStyle([
        ('GRID',       (0, 0), (-1, -1), 0.4, BLACK),
        ('VALIGN',     (0, 0), (-1, -1), 'TOP'),
        ('PADDING',    (0, 0), (-1, -1), 2),
        ('LEFTPADDING',(0, 0), (-1, -1), 3),
        ('SPAN',       (1, 3), (5,  3)),
    ]))

    ri = Table([
        [p(f'Goods Consignment Note ({booking_id})', S['ttl'])],
        [bc_el],
        [sg],
    ], colWidths=[RIGHT_W])
    ri.setStyle(TableStyle([
        ('VALIGN',       (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN',        (0, 0), (-1, 1),  'CENTER'),
        ('PADDING',      (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING',(0, 0), (-1, -1), 2),
    ]))

    hdr = Table([[lc, ri]], colWidths=[LEFT_W, RIGHT_W])
    hdr.setStyle(TableStyle([
        ('BOX',      (0, 0), (-1, -1), 0.7, BLACK),
        ('LINEAFTER',(0, 0), (0,  0),  0.5, BLACK),
        ('VALIGN',   (0, 0), (-1, -1), 'TOP'),
        ('ALIGN',    (0, 0), (0,  0),  'CENTER'),
        ('PADDING',  (0, 0), (-1, -1), 5),
    ]))
    story.append(hdr)

    # ── 2. CONSIGNOR / CONSIGNEE ─────────────────────────────────────────
    def party_cell(gstin, name, addr, tag, tagval, mobile=''):
        parts = [
            p(f'GSTIN: {gstin}', S['n8']),
            p(f'<b>{name}</b>', S['n8b']),
            p(addr, S['n8']),
        ]
        if mobile:
            parts.append(p(f'Mobile No: {mobile}', S['n8']))
        parts += [Spacer(1, 3), p(f'::{tag}::', S['n8']), p(tagval, S['n8'])]
        return parts

    party = Table([
        [p('Consignor/Shipper Details', S['n8bw']),
         p('Consignee/Receiver Details', S['n8bw'])],
        [
            party_cell(data.get('consignor_gstin',''), data.get('consignor_name',''),
                       data.get('consignor_address',''), 'Dispatch From',
                       data.get('consignor_dispatch','')),
            party_cell(data.get('consignee_gstin',''), data.get('consignee_name',''),
                       data.get('consignee_address',''), 'Ship To',
                       data.get('consignee_ship_to',''),
                       mobile=data.get('consignee_mobile','')),
        ],
    ], colWidths=[HALF, HALF])
    party.setStyle(TableStyle([
        ('BOX',        (0, 0), (-1, -1), 0.5, BLACK),
        ('GRID',       (0, 0), (-1, -1), 0.5, BLACK),
        ('BACKGROUND', (0, 0), (1,  0),  NAVY),
        ('ALIGN',      (0, 0), (-1, 0),  'CENTER'),
        ('VALIGN',     (0, 0), (-1, -1), 'TOP'),
        ('PADDING',    (0, 0), (-1, -1), 5),
    ]))
    story.append(party)

    # ── 3. INVOICE / EWAYBILL ────────────────────────────────────────────
    inv_no   = data.get('invoice_no', '')
    inv_date = data.get('invoice_date', '')
    ewaybill = data.get('ewaybill', '')

    inv = Table([[
        [p('<b>Invoice/STN No. &amp; Date:</b>', S['n8']),
         p(f'{inv_no}/{inv_date}', S['n8'])],
        [p('<b>Ewaybill Details:</b>', S['n8']),
         p(ewaybill, S['n8'])],
    ]], colWidths=[HALF, HALF])
    inv.setStyle(TableStyle([
        ('BOX',      (0, 0), (-1, -1), 0.5, BLACK),
        ('LINEAFTER',(0, 0), (0,  0),  0.5, BLACK),
        ('VALIGN',   (0, 0), (-1, -1), 'TOP'),
        ('PADDING',  (0, 0), (-1, -1), 5),
    ]))
    story.append(inv)

    # ── 4. GOODS ─────────────────────────────────────────────────────────
    G1 = 1.50 * inch
    G2 = W - G1 - 1.40*inch - 1.40*inch
    G3 = 1.40 * inch
    G4 = 1.40 * inch

    goods = Table([[
        [p('<b>Total Value of Invoice/STN:</b>', S['n8']),
         p(data.get('total_value', ''), S['n8'])],
        [p('<b>Goods Descriptions:</b>', S['n8']),
         p(data.get('goods_description', ''), S['n8'])],
        [p('<b>Quantity/Pieces:</b>', S['n8']),
         p(data.get('quantity', ''), S['n8'])],
        [p('<b>Packages/Boxes:</b>', S['n8']),
         p(data.get('packages', ''), S['n8'])],
    ]], colWidths=[G1, G2, G3, G4])
    goods.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('GRID',    (0, 0), (-1, -1), 0.5, BLACK),
        ('VALIGN',  (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(goods)

    # ── 5. TRANSIT RISK / FREIGHT / VAS ─────────────────────────────────
    risk = Table([[
        [p('<b>Transit Risk:</b>', S['n8']), p(data.get('risk_type', ''),   S['n8'])],
        [p('<b>Freight Mode:</b>', S['n8']), p(data.get('freight_mode', ''), S['n8'])],
        [p('<b>VAS:</b>',          S['n8']), p(data.get('vas', 'No'),         S['n8'])],
    ]], colWidths=[THIRD, THIRD, THIRD])
    risk.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('GRID',    (0, 0), (-1, -1), 0.5, BLACK),
        ('VALIGN',  (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(risk)

    # ── 6. WEIGHTS ───────────────────────────────────────────────────────
    wt = Table([[
        [p('<b>Actual Weight:</b>',     S['n8']), p(data.get('actual_weight', ''),     S['n8'])],
        [p('<b>Volumetric Weight:</b>', S['n8']), p(data.get('volumetric_weight', ''), S['n8'])],
        [p('<b>Charged Weight:</b>',    S['n8']), p(data.get('charged_weight', ''),    S['n8'])],
    ]], colWidths=[THIRD, THIRD, THIRD])
    wt.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('GRID',    (0, 0), (-1, -1), 0.5, BLACK),
        ('VALIGN',  (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(wt)

    # ── 7. LBH / PKGS / V.WT ────────────────────────────────────────────
    dims = data.get('goods_dimensions', '').replace('\n', '<br/>')
    lbh  = Table([[p('<b>LBH(Inch) | PKGS | V.WT:</b><br/>' + dims, S['n8'])]], colWidths=[W])
    lbh.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('VALIGN',  (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(lbh)

    # ── 8. SPECIAL REMARKS ───────────────────────────────────────────────
    rem = Table([[p(
        f'<b>Special Remarks:</b><br/><br/>'
        f'{data.get("remarks","")}<br/><br/>'
        f'<i>{data.get("consignor_name","")}</i>',
        S['n8']
    )]], colWidths=[W])
    rem.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('VALIGN',  (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(rem)

    # ── 9. TERMS & CONDITIONS ────────────────────────────────────────────
    tc_txt = (
        'Terms &amp; Conditions: This is a Non-Negotiable Goods Consignment Note. '
        'It is agreed that the goods described here in are accepted in "Said to Contain" '
        'basis as per the invoices/STNs and Ewaybills. The onus of proper documentation '
        'with respect to GST, GSTIN &amp; Ewaybill, Excise Duty, Customs and any statutory '
        'laws lies with the parties i.e. Consignor and Consignee. PD Logistics shall not '
        'be responsible/ Liable in any case of deficiency in the documents/ Statutory '
        'requirements.<br/>Carrying terms and liabilities are as per the contractual agreement.'
    )
    tc = Table([[p(tc_txt, S['n7'])]], colWidths=[W])
    tc.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('VALIGN',  (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(tc)

    # ── 10. POD ──────────────────────────────────────────────────────────
    pod_hdr = Table([[p('<b>PROOF OF DELIVERY (POD)</b>', S['n9bc'])]], colWidths=[W])
    pod_hdr.setStyle(TableStyle([
        ('BOX',        (0, 0), (-1, -1), 0.5, BLACK),
        ('BACKGROUND', (0, 0), (-1, -1), GOLD),
        ('PADDING',    (0, 0), (-1, -1), 5),
    ]))
    story.append(pod_hdr)

    pod_sub = Table([[p('Goods and Documents received in full and intact condition',
                        S['n8c'])]], colWidths=[W])
    pod_sub.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(pod_sub)

    pod_r1 = Table([
        [p('<b>Name:</b>', S['n8']),     p('<b>Mobile No:</b>', S['n8'])],
        ['', ''],
    ], colWidths=[HALF, HALF], rowHeights=[None, 18])
    pod_r1.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('GRID',    (0, 0), (-1, -1), 0.5, BLACK),
        ('VALIGN',  (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(pod_r1)

    pod_r2 = Table([
        [p('<b>Date &amp; Time:</b>', S['n8']), p('', S['n8'])],
        ['', ''],
    ], colWidths=[HALF, HALF], rowHeights=[None, 18])
    pod_r2.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('GRID',    (0, 0), (-1, -1), 0.5, BLACK),
        ('VALIGN',  (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(pod_r2)

    pod_r3 = Table([
        [p('<b>Lat, Lng:</b>', S['n8']),
         p('<b>Place:</b>',    S['n8']),
         p('<b>Sign &amp; Stamp:</b>', S['n8'])],
        ['', '', ''],
    ], colWidths=[THIRD, THIRD, THIRD], rowHeights=[None, 22])
    pod_r3.setStyle(TableStyle([
        ('BOX',     (0, 0), (-1, -1), 0.5, BLACK),
        ('GRID',    (0, 0), (-1, -1), 0.5, BLACK),
        ('VALIGN',  (0, 0), (-1, -1), 'TOP'),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(pod_r3)

    # ── 11. FOOTER ───────────────────────────────────────────────────────
    gen_by  = data.get('generated_by', '')
    ship_dt = data.get('shipping_date', '')
    gen_line = f'Generated By: {gen_by} | {ship_dt}' if gen_by else f'Generated on: {ship_dt}'

    footer = Table([
        [p(gen_line, S['ftb'])],
        [p('*This is a computer generated document and does not require a signature',
           S['ft'])],
    ], colWidths=[W])
    footer.setStyle(TableStyle([
        ('PADDING',     (0, 0), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(footer)

    doc.build(story)
    buf.seek(0)
    return buf
