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

import datetime

import xlwt
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp import api
from openerp import _
import time


class backorder_cumulated_xls(report_xls):

    def _calc_tot_inst(self,user, datas):
        env = api.Environment(self.cr, 1, {})
        if datas['from_date']:
            from_date = datas['from_date']
        else:
            from_date = time.strftime('%Y-01-01')
        if datas['to_date']:
            to_date = datas['to_date']
        else:
            to_date = time.strftime('%Y-12-31')
        if not user:
            user = None

        mvs = env['stock.move'].search_count([('date_write', '>=', from_date), ('date_write', '<=', to_date),
                                              ('picking_id.backorder_id', '!=', False),
                                              ('picking_id.picking_type_code', '=', 'outgoing'), ('contact_id', '=', user)])
        mvs_encr = env['stock.move'].search(
            [('date_write', '>=', from_date), ('date_write', '<=', to_date), ('picking_id.backorder_id', '!=', False),
             ('picking_id.picking_type_code', '=', 'outgoing'),('state','not in', ('done','cancel')), ('contact_id', '=', user)])
        mvs_cancel = env['stock.move'].search_count(
            [('date_write', '>=', from_date), ('date_write', '<=', to_date), ('picking_id.backorder_id', '!=', False),
             ('picking_id.picking_type_code', '=', 'outgoing'), ('state', '=',  'cancel'),
             ('contact_id', '=', user)])
        mvs_done = env['stock.move'].search_count(
            [('date_write', '>=', from_date), ('date_write', '<=', to_date), ('picking_id.backorder_id', '!=', False),
             ('picking_id.picking_type_code', '=', 'outgoing'), ('state', '=', 'done'),
             ('contact_id', '=', user)])

        inst_t1 = mvs
        inst_t2 = len(mvs_encr.ids)
        inst_t6 = mvs_done
        inst_t7 = mvs_cancel
        inst_t3 = 0.0
        inst_t4 = 0.0
        inst_t10 = 0.0
        inst_t11 = 0.0
        inst_t5 = 0.0
        inst_t8 = 0.0
        inst_t9 = 0.0
        for mv in mvs_encr:
            line_order = env['sale.order.line'].search([('reliquat_stk_mv_id', '=', mv.id)])

            if line_order:
                tomorrow = datetime.datetime.strptime(mv.date_write, '%Y-%m-%d %H:%M:%S') + datetime.timedelta(4)
                sale_orders = line_order.order_id
                if sale_orders[0].create_date <= datetime.datetime.strftime(tomorrow,'%Y-%m-%d %H:%M:%S') :
                    inst_t11 = inst_t11 + 1
                else:
                    inst_t10 = inst_t10 + 1
            if mv.with_context({'lang' : 'US_us'}).instance_processing_state == _('untreated'):
                inst_t3 = inst_t3 + 1
                if mv.state == 'assigned':
                    inst_t8 = inst_t8 + 1
                elif mv.state == 'confirmed':
                    inst_t9 = inst_t9 + 1
            elif mv.with_context({'lang' : 'US_us'}).instance_processing_state in (_('processed'), _('confirmed')):
                inst_t4 = inst_t4 + 1
                if mv.state == 'assigned':
                    inst_t8 = inst_t8 + 1
                elif mv.state == 'confirmed':
                    inst_t9 = inst_t9 + 1
                if mv.with_context({'lang' : 'US_us'}).instance_processing_state == _('confirmed'):
                    inst_t5 = inst_t5 + 1

        if inst_t4:
            inst_t10 = (inst_t10 * 100) / inst_t4
            inst_t11 = (inst_t11 * 100) / inst_t4
        if inst_t2:
            inst_t3 = (inst_t3 * 100) / inst_t2
            inst_t4 = (inst_t4 * 100) / inst_t2
            inst_t5 = (inst_t5 * 100) / inst_t2
            inst_t8 = (inst_t8 * 100) / inst_t2
            inst_t9 = (inst_t9 * 100) / inst_t2

        if inst_t1:
            inst_t6 = (inst_t6 * 100) / inst_t1
            inst_t7 = (inst_t7 * 100) / inst_t1
        return inst_t1, inst_t2, inst_t3, inst_t4, inst_t5, inst_t6, inst_t7, inst_t8, inst_t9, inst_t10, inst_t11

    def generate_xls_report(self, _p, _xs, data, objects, wb):
        env = api.Environment(self.cr, 1, {})
        datas = data['form'][0]
        report_name = "Suivi Instances"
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
        cell_style = xlwt.easyxf('font: bold true, height 200;' + _xs['bottom']+_xs['fill_blue'])

        c_specs = [('report_name', 4, 0, 'text', _("Suivi des instances")), ]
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
        decimal_format = '0.00'
        decimal_format2 = '0'
        valu_cell_style_center = xlwt.easyxf(valu_cell_format + _xs['center'],num_format_str=decimal_format)
        valu_cell_style_center2 = xlwt.easyxf(valu_cell_format + _xs['center'], num_format_str=decimal_format2)
        lf_cell_format = _xs['bold'] + _xs['borders_all']
        rh_cell_style_left = xlwt.easyxf(lf_cell_format + _xs['left'])

        #list column
        c_specs=[]
        c_specs.append(('appro', 1, 25, 'text', _('Appro'), None, rh_cell_fill_style_left))
        c_specs.append(('periode', 1, 25, 'text', _('Tot. INS. de la periode'), None, rh_cell_style_center))
        c_specs.append(('encour', 1, 25, 'text', _('Tot. INS. en cour'), None, rh_cell_style_center))
        c_specs.append(('nontraite', 1, 25, 'text', _('(%)Non traitee / encour '), None, rh_cell_style_center))
        c_specs.append(('traite', 1, 25, 'text', _('(%)Traitee / encour'), None, rh_cell_style_center))
        c_specs.append(('confirmed', 1, 25, 'text', _('(%)Confirmee / Traitee'), None, rh_cell_style_center))
        c_specs.append(('done', 1, 25, 'text', _('(%)Terminee / tot periode '), None, rh_cell_style_center))
        c_specs.append(('cancel', 1, 25, 'text', _('(%)Annulee / tot periode'), None, rh_cell_style_center))
        c_specs.append(('dispo', 1, 25, 'text', _('(%)Dispo / encour'), None, rh_cell_style_center))
        c_specs.append(('enattente', 1, 25, 'text', _('(%)En attente / encour'), None, rh_cell_style_center))
        c_specs.append(('horsdelai', 1, 25, 'text', _('(%)Traitee hors delai'), None, rh_cell_style_center))
        c_specs.append(('dansdelai', 1, 25, 'text', _('(%)Traitee dans delai'), None, rh_cell_style_center))

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=rh_cell_style,set_column_size=True)
        ws.set_horz_split_pos(row_pos)

        self.cr.execute("select distinct(user_id) from res_partner where supplier=True")
        users = self.cr.fetchall()
        for usr in users:
            c_specs=[]
            if usr:
                user_obj = env['res.users'].browse(usr)
                user = user_obj.name
            c_specs.append((user, 1, 25, 'text', user, None, rh_cell_style_left))

            inst_t1, inst_t2, inst_t3, inst_t4, inst_t5, inst_t6, inst_t7, inst_t8, inst_t9, inst_t10, inst_t11 = self._calc_tot_inst(user, datas)
            c_specs.append(('inst_t1', 1, 25, 'number', inst_t1 or 0, None, valu_cell_style_center2))
            c_specs.append(('inst_t2', 1, 25, 'number', inst_t2 or 0, None, valu_cell_style_center2))
            c_specs.append(('inst_t3', 1, 25, 'number', inst_t3 or 0, None, valu_cell_style_center))
            c_specs.append(('inst_t4', 1, 25, 'number', inst_t4 or 0, None, valu_cell_style_center))
            c_specs.append(('inst_t5', 1, 25, 'number', inst_t5 or 0, None, valu_cell_style_center))
            c_specs.append(('inst_t6', 1, 25, 'number', inst_t6 or 0, None, valu_cell_style_center))
            c_specs.append(('inst_t7', 1, 25, 'number', inst_t7 or 0, None, valu_cell_style_center))
            c_specs.append(('inst_t8', 1, 25, 'number', inst_t8 or 0, None, valu_cell_style_center))
            c_specs.append(('inst_t9', 1, 25, 'number', inst_t9 or 0, None, valu_cell_style_center))
            c_specs.append(('inst_t10', 1, 25, 'number', inst_t10 or 0, None, valu_cell_style_center))
            c_specs.append(('inst_t11', 1, 25, 'number', inst_t11 or 0, None, valu_cell_style_center))

            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row( ws, row_pos, row_data, row_style=value_cell_style,set_column_size=True)
            ws.set_horz_split_pos(row_pos)



backorder_cumulated_xls('report.sale_reporting.backorder_cumulated_xls', 'stock.move')





