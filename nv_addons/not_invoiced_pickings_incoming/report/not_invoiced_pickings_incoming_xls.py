# -*- coding: utf-8 -*-

import xlwt
from datetime import datetime
from openerp.osv import orm
from openerp.report import report_sxw
from openerp.addons.report_xls.report_xls import report_xls
from openerp.addons.report_xls.utils import rowcol_to_cell
from openerp.tools.translate import translate, _
import time
import logging
_logger = logging.getLogger(__name__)

_ir_translation_name = 'not.invoiced.pickings.incoming'

class not_invoiced_pickings_incoming_xls(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(not_invoiced_pickings_incoming_xls, self).__init__(
            cr, uid, name, context=context)
        self.localcontext.update({
            'datetime': datetime,
        })

class not_invoiced_pickings_incoming(report_xls):

    def __init__(self, name, table, rml=False, parser=False, header=True,
                 store=False):
        super(not_invoiced_pickings_incoming, self).__init__(
            name, table, rml, parser, header, store)

        # Cell Styles
        _xs = self.xls_styles
        # header
        rh_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
        self.rh_cell_style = xlwt.easyxf(rh_cell_format)
        self.rh_cell_style_center = xlwt.easyxf(rh_cell_format + _xs['center'])
        self.rh_cell_style_right = xlwt.easyxf(rh_cell_format + _xs['right'])
        # lines
        aml_cell_format = _xs['borders_all']
        self.aml_cell_style = xlwt.easyxf(aml_cell_format)
        self.aml_cell_style_center = xlwt.easyxf(
            aml_cell_format + _xs['center'])
        self.aml_cell_style_date = xlwt.easyxf(
            aml_cell_format + _xs['left'],
            num_format_str='0.00')
        self.aml_cell_style_decimal = xlwt.easyxf(
            aml_cell_format + _xs['right'],
            num_format_str='0.00')
        # totals
        rt_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
        self.rt_cell_style = xlwt.easyxf(rt_cell_format)
        self.rt_cell_style_right = xlwt.easyxf(rt_cell_format + _xs['right'])
        self.rt_cell_style_decimal = xlwt.easyxf(
            rt_cell_format + _xs['right'],
            num_format_str='0.00')


    def generate_xls_report(self, _p, _xs, data, objects, wb):
        report_name = _("Bon de Reception")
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
        cell_style = xlwt.easyxf(_xs['xls_title'])
        c_specs = [
            ('report_name', 1, 0, 'text', report_name),
        ]
        row_data = self.xls_row_template(c_specs, ['report_name'])
        row_pos = self.xls_write_row(
            ws, row_pos, row_data, row_style=cell_style)
        row_pos += 1

        # Column headers

        c_specs = [
            ('partner', 1, 40, 'text', 'Partenaire', None, self.rh_cell_style_center),
            ('date', 1, 20, 'text', 'Date transfert', None, self.rh_cell_style_center),
            ('number', 1, 20, 'text', 'Numéro', None, self.rh_cell_style_center),
            ('amount_total', 1, 25, 'text', 'Total EUR', None, self.rh_cell_style_center),
        ]

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(
            ws, row_pos, row_data, row_style=self.rh_cell_style,
            set_column_size=True)
        ws.set_horz_split_pos(row_pos)

        sum_amount_total = 0.0
        amount_total=0.0
        for picking in objects:
            if picking.picking_type_code=='incoming':
                amount_total=picking.amount_total
            else:
                amount_total=(1)*picking.amount_total
            c_specs = [
                ('partner', 1, 40, 'text', picking.partner_id.name, None, self.aml_cell_style),
                ('date', 1, 20, 'text', time.strftime('%d/%m/%Y', time.strptime(picking.date_done, '%Y-%m-%d %H:%M:%S')) if picking.date_done else '', None,
                 self.aml_cell_style_center),
                ('number', 1, 20, 'text', picking.name, None, self.aml_cell_style_center),
                ('amount_total', 1, 25, 'number', amount_total, None, self.aml_cell_style_decimal),
            ]

            sum_amount_total += amount_total

            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=self.aml_cell_style)

        c_specs = [
            ('partner', 1, 40, 'text', '', None, self.rt_cell_style_right),
            ('date', 1, 20, 'text', '', None,self.rt_cell_style_right),
            ('number', 1, 20, 'text', '', None, self.rt_cell_style_right),
            ('amount_total', 1, 25, 'number', sum_amount_total, None, self.rt_cell_style_decimal),
        ]

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=self.rt_cell_style)

not_invoiced_pickings_incoming('report.not.invoiced.pickings.incoming',
              'stock.picking',
              parser=not_invoiced_pickings_incoming_xls)
