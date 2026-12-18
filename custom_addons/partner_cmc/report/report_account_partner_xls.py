# -*- coding: utf-8 -*-
# Copyright 2009-2016 Noviat
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
import xlwt
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
import time
from openerp import _



class report_account_partner_xls(report_xls):

    def generate_xls_report(self, _p, _xs, data, objects,wb):

        datas= data['form']
        ws = wb.add_sheet('name')
        ws.panes_frozen = True
        ws.remove_splits = True
        ws.portrait = 0  # Landscape
        ws.fit_width_to_pages = 1
        row_pos = 0

        # set print header/footer
        ws.header_str = self.xls_headers['standard']
        ws.footer_str = self.xls_footers['standard']

        # Title
        date1=time.strftime('%d/%m/%Y',time.strptime(datas['date_account'], "%Y-%m-%d"))
        date2=time.strftime('%d/%m/%Y',time.localtime())
        cell_style = xlwt.easyxf('font: bold true, height 200;' + _xs['bottom']+ _xs['fill_blue'])
        periode='Date export: '+ date2 +' Date du solde: ' + date1
        c_specs = [  ('report_name', 4, 0, 'text', "Vue par compte collectif: %s" % periode ),    ]
        row_data = self.xls_row_template(c_specs, ['report_name'])
        row_pos = self.xls_write_row(
            ws, row_pos, row_data, row_style=cell_style)
        row_pos += 1

        # Column headers
        rh_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
        rh_cell_style = xlwt.easyxf(rh_cell_format)
        rh_cell_style_center = xlwt.easyxf(rh_cell_format + _xs['center'])
        rh_cell_fill_style_left = xlwt.easyxf(rh_cell_format + _xs['left'])
        valu_cell_format = _xs['borders_all']
        value_cell_style = xlwt.easyxf(valu_cell_format)
        decimal_format = '0.000'
        valu_cell_style_center = xlwt.easyxf(valu_cell_format + _xs['center'],num_format_str=decimal_format)
        lf_cell_format = _xs['bold'] + _xs['borders_all']
        rh_cell_style_left = xlwt.easyxf(lf_cell_format + _xs['left'])
        c_specs=[]
        c_specs.append(('client', 1, 40, 'text', _('Client'), None, rh_cell_fill_style_left))
        c_specs.append(('c1', 1, 25, 'text', _('Solde Client'), None, rh_cell_style_center))
        c_specs.append(('c2', 1, 25, 'text', _('Chèques en coffre'), None, rh_cell_style_center))
        c_specs.append(('c3', 1, 25, 'text', _('Traites en coffre'), None, rh_cell_style_center))
        c_specs.append(('c4', 1, 25, 'text', _("Traites à l'escompte"), None, rh_cell_style_center))
        c_specs.append(('c5', 1, 25, 'text', _('Chèques impayés'), None, rh_cell_style_center))
        c_specs.append(('c6', 1, 25, 'text', _('Traites Impayés'), None, rh_cell_style_center))
        c_specs.append(('c7', 1, 25, 'text', _('Total Engagement'), None, rh_cell_style_center))
        c_specs.append(('c8', 1, 25, 'text', _('Montant Assuré'), None, rh_cell_style_center))
        c_specs.append(('c9', 1, 25, 'text', _('Chèque de garantie'), None, rh_cell_style_center))
        c_specs.append(('c10', 1, 25, 'text', _('Total Couverture'), None, rh_cell_style_center))
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rh_cell_style,set_column_size=True)
        ws.set_horz_split_pos(row_pos)

        for o in objects:
            c_specs=[]
            c_specs.append(('client', 1, 40, 'text', o.name, None, rh_cell_fill_style_left))
            c_specs.append(('c1', 1, 25, 'number', o._get_compte_customer(datas), None, rh_cell_style_center))
            c_specs.append(('c2', 1, 25, 'number', o._get_compte_cheque(datas), None, rh_cell_style_center))
            c_specs.append(('c3', 1, 25, 'number', o._get_compte_traite(datas), None, rh_cell_style_center))
            c_specs.append(('c4', 1, 25, 'number', o._get_compte_traite_escompte(datas), None, rh_cell_style_center))
            c_specs.append(('c5', 1, 25, 'number', o._get_compte_cheque_impayed(datas), None, rh_cell_style_center))
            c_specs.append(('c6', 1, 25, 'number', o._get_compte_traite_impayed(datas), None, rh_cell_style_center))
            c_specs.append(('c7', 1, 25, 'number', o._get_total_due(datas), None, rh_cell_style_center))
            c_specs.append(('c8', 1, 25, 'number', o.insurance_credit_limit, None, rh_cell_style_center))
            c_specs.append(('c9', 1, 25, 'number', o.warranty_check, None, rh_cell_style_center))
            c_specs.append(('c10', 1, 25, 'number', o.total_covert, None, rh_cell_style_center))

            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=value_cell_style,set_column_size=True)
            ws.set_horz_split_pos(row_pos)
            
        #Total
        rt_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
        rt_cell_style_right = xlwt.easyxf(rt_cell_format + _xs['center'])
        rt_cell_style_decimal = xlwt.easyxf( rt_cell_format + _xs['center'], decimal_format)
        absl_cnt = len(objects)

        c_specs = [('empty', 1, 0, 'text', 'Total')]
        for i in range(10):
            j = i + 1
            amount_start = rowcol_to_cell(row_pos - absl_cnt, j)
            amount_stop = rowcol_to_cell(row_pos - 1, j)
            total_formula = 'SUM(%s:%s)' % (amount_start, amount_stop)
            j+=1
            c_specs += [('total_%s' % j, 1, 0, 'number', None,   total_formula, rt_cell_style_decimal), ]
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=rt_cell_style_right)

report_account_partner_xls('report.partner_cmc.report_account_partner_xls', 'res.partner' )
