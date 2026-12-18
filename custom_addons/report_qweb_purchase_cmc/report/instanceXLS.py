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


class instance_arap_print_xls(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(instance_arap_print_xls, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'datetime': datetime,

        })


class instance_xls(report_xls):
    def generate_xls_report(self, _p, _xs, data, objects, wb):
        datas = _p['data']['form']
        picking_ids = datas['picking_ids']
        invoice = datas['number']
        num = ''
        moves_product_ids = []
        if len(picking_ids):
            for pick in self.pool.get('stock.picking').browse(self.cr, self.uid, picking_ids, context=None):
                num = num + '[' + pick.name + ']' + ' '
                for move in pick.move_lines:
                    moves_product_ids = moves_product_ids + [move.product_id.id]
        report_name = "Card Balance"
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
        cell_style = xlwt.easyxf('font: bold true, height 200;' + _xs['bottom'] + _xs['fill_blue'] + _xs['center'])
        var = str(invoice) + ' Picking Number ' + num
        c_specs = [('report_name', 5, 0, 'text', "Card Balance: Invoice %s" % var), ]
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
        c_specs.append(('number', 1, 20, 'text', _('Number'), None, rh_cell_style_center))
        c_specs.append(('date', 1, 20, 'text', _('Date'), None, rh_cell_style_center))
        c_specs.append(('customer', 1, 20, 'text', _('Customer'), None, rh_cell_style_center))
        c_specs.append(('article', 1, 20, 'text', _('Article'), None, rh_cell_style_center))
        c_specs.append(('quantity', 1, 20, 'text', _('Q.CMDEE'), None, rh_cell_style_center))
        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=rh_cell_style, set_column_size=True)
        ws.set_horz_split_pos(row_pos)

        pick_obj = self.pool.get('stock.picking')
        pick_ids = pick_obj.search(self.cr, self.uid, [('name', 'ilike', '%nstance%'), ('state', '!=', 'cancel')],context=None)
        if pick_ids and picking_ids and moves_product_ids:
            self.cr.execute("SELECT sp.name, sp.create_date, rp.name, p.default_code, move.product_uos_qty "
                            "FROM res_partner rp, stock_picking sp,stock_move move,product_product p, stock_picking_type t "
                            "WHERE sp.picking_type_id = t.id AND t.code ='outgoing' AND sp.partner_id=rp.id "
                            "AND move.picking_id=sp.id AND p.id=move.product_id AND move.product_id in "
                            "(SELECT moves.product_id FROM stock_move moves WHERE moves.picking_id in %s ) "
                            "AND sp.id in %s AND move.product_id in %s and move.state!='cancel'"
                            "order by sp.create_date DESC ", (tuple(picking_ids), tuple(pick_ids), tuple(moves_product_ids)))
            i = 0
            for valeur in self.cr.fetchall():
                c_specs = []
                date = time.strftime('%d/%m/%Y', time.strptime(valeur[1], "%Y-%m-%d %H:%M:%S.%f"))
                c_specs.append((valeur[0], 1, 20, 'text', valeur[0], None, valu_cell_style_center))
                c_specs.append((date, 1, 20, 'text', date, None, valu_cell_style_center))
                c_specs.append((valeur[2], 1, 20, 'text', valeur[2], None, valu_cell_style_center))
                c_specs.append((valeur[3], 1, 20, 'text', valeur[3], None, valu_cell_style_center))
                c_specs.append((valeur[4], 1, 20, 'number', valeur[4], None, valu_cell_style_center))
                i += 1
                row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
                row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=value_cell_style, set_column_size=True)
                ws.set_horz_split_pos(row_pos)


            self.cr.execute("select sp.name, sp.create_date, rp.name, p.default_code, move.product_uos_qty"
                            " from res_partner rp, stock_picking sp, stock_move move,product_product p, stock_picking_type t"
                            " where rp.id=sp.partner_id and p.id=move.product_id and sp.id=move.picking_id "
                            " and sp.backorder_id IS NULL and sp.picking_type_id = t.id and t.code ='outgoing' and sp.state not in ('cancel', 'done')"
                            " and sp.create_date < %s AND move.product_id in %s and move.state!='cancel'"
                            "order by sp.create_date DESC ", (datetime.now(),tuple(moves_product_ids)))
            i = 0
            for valeur in self.cr.fetchall():
                c_specs = []
                date = time.strftime('%d/%m/%Y', time.strptime(valeur[1], "%Y-%m-%d %H:%M:%S.%f"))
                c_specs.append((valeur[0], 1, 20, 'text', valeur[0], None, valu_cell_style_center))
                c_specs.append((date, 1, 20, 'text', date, None, valu_cell_style_center))
                c_specs.append((valeur[2], 1, 20, 'text', valeur[2], None, valu_cell_style_center))
                c_specs.append((valeur[3], 1, 20, 'text', valeur[3], None, valu_cell_style_center))
                c_specs.append((valeur[4], 1, 20, 'number', valeur[4], None, valu_cell_style_center))
                i += 1
                row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
                row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=value_cell_style, set_column_size=True)
                ws.set_horz_split_pos(row_pos)

instance_xls('report.instanceXLS', 'account.invoice', parser=instance_arap_print_xls)





