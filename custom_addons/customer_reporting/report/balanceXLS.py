# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#
#    Copyright (c) 2013-2015 Noviat nv/sa (www.noviat.com).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program. If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

try:
    import xlwt
except:
    xlwt = None
from datetime import datetime
import time
from openerp.report import report_sxw
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.tools.translate import _


class balance_arap_print_xls(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(balance_arap_print_xls, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'datetime': datetime,

        })


class balance_xls(report_xls):
    def generate_xls_report(self, _p, _xs, data, objects, wb):
        datas = _p['data']['form']
        to_date = datas['to_date']
        partner = self.pool.get('res.partner')
        report_name = "customer Balance"
        ws = wb.add_sheet(report_name[:31])
        ws.panes_frozen = True
        ws.remove_splits = True
        ws.portrait = 0  # Landscape
        ws.fit_width_to_pages = 1
        row_pos = 1
        # set print header/footer
        ws.header_str = self.xls_headers['standard']
        ws.footer_str = self.xls_footers['standard']

        # Title
        date = time.strftime('%d/%m/%Y', time.strptime(to_date, "%Y-%m-%d"))
        cell_style = xlwt.easyxf('font: bold true, height 200;' + _xs['bottom'] + _xs['fill_blue'])
        periode = 'Au: ' +date
        c_specs = [('report_name', 3, 0, 'text', "Customer Balance %s" % periode), ]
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
        c_specs.append(('Compte', 1, 20, 'text', _('Compte'), None, rh_cell_style_center))
        c_specs.append(('customer', 1, 20, 'text', _('Customer'), None, rh_cell_style_center))
        c_specs.append(('debit', 1, 20, 'text', _('Debit'), None, rh_cell_style_center))
        c_specs.append(('credit', 1, 20, 'text', _('Credit'), None, rh_cell_style_center))
        c_specs.append(('solde', 1, 20, 'text', _('Solde'), None, rh_cell_style_center))
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=rh_cell_style, set_column_size=True)
        ws.set_horz_split_pos(row_pos)
        sqlstr = """select
                          p.name,
                          (select COALESCE(sum(debit),0)),
                          (select COALESCE(sum(credit),0)),
                          p.id,
                          ((select COALESCE(sum(debit),0))-(select COALESCE(sum(credit),0)))
                    from
                          customer_balance c JOIN res_partner p ON c.partner_id = p.id
                    where
                          c.date <= %s
                    group by
                          p.name,
                          p.id """
        self.cr.execute(sqlstr, (to_date, ))
        i = 0
        for valeur in self.cr.fetchall():
            c_specs = []
            c_specs.append((valeur[3], 1, 20, 'text', partner.browse(self.cr,self.uid, valeur[3]).property_account_receivable.code, None, valu_cell_style_center))
            c_specs.append((valeur[0], 1, 20, 'text', valeur[0], None, valu_cell_style_center))
            c_specs.append((valeur[1], 1, 20, 'number', valeur[1], None, valu_cell_style_center))
            c_specs.append((valeur[2], 1, 20, 'number', valeur[2], None, valu_cell_style_center))
            c_specs.append((valeur[4], 1, 20, 'number', valeur[4], None, valu_cell_style_center))
            i += 1
            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=value_cell_style, set_column_size=True)
            ws.set_horz_split_pos(row_pos)

        # Total
        rt_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
        rt_cell_style_right = xlwt.easyxf(rt_cell_format + _xs['center'])
        rt_cell_style_decimal = xlwt.easyxf(rt_cell_format + _xs['center'], decimal_format)
        absl_cnt = i
        j = 1
        c_specs = [('empty', 1, 0, 'text', 'Total')]
        for val in range(4):
            amount_start = rowcol_to_cell(row_pos - absl_cnt, j)
            amount_stop = rowcol_to_cell(row_pos - 1, j)
            total_formula = 'SUM(%s:%s)' % (amount_start, amount_stop)
            j += 1
            c_specs += [('total_%s' % j, 1, 0, 'number', None, total_formula, rt_cell_style_decimal), ]
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=rt_cell_style_right)


balance_xls('report.balanceXLS', 'customer.balance', parser=balance_arap_print_xls)





