# -*- coding: utf-8 -*-
import xlwt
from datetime import datetime
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.addons.insurance_cmc.report.recap_facture \
    import recap_facture
from openerp.tools.translate import _
import time
from datetime import date

class recap_facture_xls(report_xls):

    def generate_xls_report(self, _p, _xs, data, objects, wb):
        datas = _p['data']['form']

        start_date = datas['date_from']
        end_date = datas['date_to']

        report_name = "Récapitulatif des factures assurées"

        ws = wb.add_sheet(report_name[:31])
        ws.panes_frozen = True
        ws.remove_splits = True
        ws.portrait = 0  # Landscape
        ws.fit_width_to_pages = 1
        row_pos = 0
        # set print header/footer
        ws.header_str = self.xls_headers['standard']
        ws.footer_str = self.xls_footers['standard']

        # Title
        date1 = time.strftime('%d/%m/%Y', time.strptime(start_date, "%Y-%m-%d"))
        date2 = time.strftime('%d/%m/%Y', time.strptime(end_date, "%Y-%m-%d"))
        cell_style = xlwt.easyxf('font: bold true, height 200;' + _xs['bottom'] + _xs['fill_blue'])
        periode = 'du:' + ' ' + date1 + ' ' + 'au:' + ' ' + date2

        c_specs = [('report_name', 17, 0, 'text',report_name + " %s" % periode), ]
        row_data = self.xls_row_template(c_specs, ['report_name'])
        row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=cell_style)
        row_pos += 1

        # Column headers
        rh_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
        rh_cell_style = xlwt.easyxf(rh_cell_format)
        rh_cell_style_center = xlwt.easyxf(rh_cell_format + _xs['center'])
        rh_cell_fill_style_left = xlwt.easyxf(rh_cell_format + _xs['left'])
        valu_cell_format = _xs['borders_all']
        value_cell_style = xlwt.easyxf(valu_cell_format)
        decimal_format = '0.000'
        valu_cell_style_center = xlwt.easyxf(valu_cell_format + _xs['center'], num_format_str=decimal_format)
        lf_cell_format = _xs['bold'] + _xs['borders_all']
        rh_cell_style_left = xlwt.easyxf(lf_cell_format + _xs['left'])

        c_specs = []
        c_specs.append(('ref', 1, 20, 'text', 'Réf', None, rh_cell_style_center))
        c_specs.append(('customer', 1, 40, 'text', 'Client', None, rh_cell_style_center))
        c_specs.append(('total', 1, 20, 'text', 'Total', None, rh_cell_style_center))
        c_specs.append(('rules', 1, 20, 'text', 'Rules', None, rh_cell_style_center))
        c_specs.append(('rest', 1, 20, 'text', 'Reste', None, rh_cell_style_center))
        c_specs.append(('rest0', 1, 20, 'text', 'Reste supp0', None, rh_cell_style_center))
        c_specs.append(('solde_client', 1, 20, 'text', 'Solde Client', None, rh_cell_style_center))
        c_specs.append(('cheques_coffre', 1, 20, 'text', 'Chèques en coffre', None, rh_cell_style_center))
        c_specs.append(('traites_coffre', 1, 20, 'text', 'Traites en coffre', None, rh_cell_style_center))
        c_specs.append(('traites_escompte', 1, 20, 'text', "Traites à l'escompte", None, rh_cell_style_center))
        c_specs.append(('cheques_impayes', 1, 20, 'text', 'Chèques impayés', None, rh_cell_style_center))
        c_specs.append(('traites_impayes', 1, 20, 'text', 'Traites Impayés', None, rh_cell_style_center))
        c_specs.append(('total_engagement', 1, 20, 'text', 'Total Engagement', None, rh_cell_style_center))
        c_specs.append(('montant_assure', 1, 20, 'text', 'Montant Assuré', None, rh_cell_style_center))
        c_specs.append(('cheque_garantie', 1, 20, 'text', 'Chèque de garantie', None, rh_cell_style_center))
        c_specs.append(('total_couverture', 1, 20, 'text', 'Total Couverture', None, rh_cell_style_center))
        c_specs.append(('total_assurance_a_declarer_1', 1, 30, 'text', 'Montant assurance à déclarer 1  = MIN(CA de la période;Total engagement;Montant Assuré)', None, rh_cell_style_center))
        c_specs.append(('total_assurance_a_declarer_2', 1, 30, 'text', 'Montant assurance à déclarer 2 = MIN(CA de la période;Total engagement)', None, rh_cell_style_center))
        c_specs.append(('total_assurance_a_declarer_3', 1, 30, 'text', 'Montant assurance à déclarer 3: = MIN (Reste sup0;MONTANT ASSURE)', None, rh_cell_style_center))
        c_specs.append(('total_assurance_a_declarer_4', 1, 30, 'text', 'MONTANT A ASSURER DEF = MIN (Reste sup0;Montant assurance à déclarer 2)', None, rh_cell_style_center))
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=rh_cell_style, set_column_size=True)

        for line in _p.lines(data):
            partner = self.pool.get('res.partner').browse(self.cr, self.uid, line[4])
            c_specs=[]
            c_specs.append(('ref', 1, 20, 'text', str(line[3]) if line[3] != 0 else '', None, valu_cell_style_center))
            c_specs.append(('customer', 1, 40, 'text', line[2], None, valu_cell_style_center))
            c_specs.append(('total', 1, 20, 'number', line[0], None, valu_cell_style_center))
            c_specs.append(('rules', 1, 20, 'number', line[0] - line[1], None, valu_cell_style_center))
            c_specs.append(('rest', 1, 20, 'number', line[1], None, valu_cell_style_center))
            if line[1] > 0:
                rest0 = line[1]
            else:
                rest0 = 0.00

            c_specs.append(('rest0', 1, 20, 'number', rest0, None, valu_cell_style_center))
            datas['date_account'] = date.today()
            c_specs.append(('solde_client', 1, 20, 'number', partner._get_compte_customer(datas), None, valu_cell_style_center))
            c_specs.append(('cheques_coffre', 1, 20, 'number', partner._get_compte_cheque(datas), None, valu_cell_style_center))
            c_specs.append(('traites_coffre', 1, 20, 'number', partner._get_compte_traite(datas), None, valu_cell_style_center))
            c_specs.append(('traites_escompte', 1, 20, 'number', partner._get_compte_traite_escompte(datas), None, valu_cell_style_center))
            c_specs.append(('cheques_impayes', 1, 20, 'number', partner._get_compte_cheque_impayed(datas), None, valu_cell_style_center))
            c_specs.append(('traites_impayes', 1, 20, 'number', partner._get_compte_traite_impayed(datas), None, valu_cell_style_center))
            c_specs.append(('total_engagement', 1, 20, 'number', partner._get_total_due(datas), None, valu_cell_style_center))
            c_specs.append(('montant_assure', 1, 20, 'number', partner.insurance_credit_limit, None, valu_cell_style_center))
            c_specs.append(('cheque_garantie', 1, 20, 'number', partner.warranty_check, None, valu_cell_style_center))
            c_specs.append(('total_couverture', 1, 20, 'number', partner.total_covert, None, valu_cell_style_center))
            c_specs.append(('total_assurance_a_declarer_1', 1, 30, 'number', min(line[0], partner._get_total_due(datas), partner.insurance_credit_limit), None, valu_cell_style_center))
            c_specs.append(('total_assurance_a_declarer_2', 1, 30, 'number', min(line[0], partner._get_total_due(datas)), None, valu_cell_style_center))
            c_specs.append(('total_assurance_a_declarer_3', 1, 30, 'number', min(rest0, partner.insurance_credit_limit), None, valu_cell_style_center))
            d2 = min(line[0], partner._get_total_due(datas))
            c_specs.append(('total_assurance_a_declarer_4', 1, 30, 'number', min(rest0, d2), None, valu_cell_style_center))

            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=value_cell_style, set_column_size=True)
            ws.set_horz_split_pos(row_pos)

        c_specs = []
        c_specs.append(('totals', 2, 20, 'text', _('Totaux'), None, rh_cell_style_center))
        c_specs.append(('total', 1, 20, 'number', _p.total(data), None, rh_cell_style_center))
        c_specs.append(('rules', 1, 20, 'number', _p.total_regl(data), None, rh_cell_style_center))
        c_specs.append(('rest', 1, 20, 'number', _p.total_balance(data), None, rh_cell_style_center))
        c_specs.append(('tt', 12, 20, 'text', '', None, rh_cell_style_center))
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=rh_cell_style, set_column_size=True)

recap_facture_xls('report.recap_facture_xls', 'res.partner', parser=recap_facture)