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

_ir_translation_name = 'account.invoice.list.xls'

class account_invoice_xls_parser(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(account_invoice_xls_parser, self).__init__(
            cr, uid, name, context=context)
        self.localcontext.update({
            'datetime': datetime,
        })

class account_invoice_xls(report_xls):

    def __init__(self, name, table, rml=False, parser=False, header=True,
                 store=False):
        super(account_invoice_xls, self).__init__(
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
            num_format_str='0.000')
        self.aml_cell_style_decimal = xlwt.easyxf(
            aml_cell_format + _xs['right'],
            num_format_str='0.000')
        # totals
        rt_cell_format = _xs['bold'] + _xs['fill'] + _xs['borders_all']
        self.rt_cell_style = xlwt.easyxf(rt_cell_format)
        self.rt_cell_style_right = xlwt.easyxf(rt_cell_format + _xs['right'])
        self.rt_cell_style_decimal = xlwt.easyxf(
            rt_cell_format + _xs['right'],
            num_format_str='0.000')


    def generate_xls_report(self, _p, _xs, data, objects, wb):
        report_name = _("Factures")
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
            ('date_invoice', 1, 20, 'text', 'Date facture', None, self.rh_cell_style_center),
            ('number', 1, 20, 'text', 'Numéro', None, self.rh_cell_style_center),
            ('reference', 1, 20, 'text', 'N° facture fournisseur', None, self.rh_cell_style_center),
            ('account', 1, 30, 'text', 'Compte', None, self.rh_cell_style_center),
            ('date_due', 1, 20, 'text', "Date d'échéance", None, self.rh_cell_style_center),
            ('origin', 1, 20, 'text', "Document d'origine", None, self.rh_cell_style_center),
            ('residual', 1, 20, 'text', 'Balance', None, self.rh_cell_style_center),
            ('amount_untaxed', 1, 20, 'text', 'Sous-total', None, self.rh_cell_style_center),
            ('amount_total', 1, 25, 'text', 'Total en devise facture', None, self.rh_cell_style_center),
            ('currency', 1, 10, 'text', 'Devise', None, self.rh_cell_style_center),
            ('cc_residual', 1, 25, 'text', 'Balance en devise société', None, self.rh_cell_style_center),
            ('cc_amount_total', 1, 25, 'text', 'Total en devise société', None, self.rh_cell_style_center),
            ('state', 1, 20, 'text', 'État', None, self.rh_cell_style_center),
        ]

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(
            ws, row_pos, row_data, row_style=self.rh_cell_style,
            set_column_size=True)
        ws.set_horz_split_pos(row_pos)

        sum_residual = 0.0
        sum_amount_untaxed = 0.0
        sum_amount_total = 0.0
        sum_cc_residual = 0.0
        sum_cc_amount_total = 0.0

        for invoice in objects:

            if invoice.state == 'draft':
                state = 'Brouillon'
            elif invoice.state == 'open':
                state = 'Ouverte'
            elif invoice.state == 'paid':
                state = 'Payé'
            elif invoice.state == 'cancel':
                state = 'Annulée'
            else:
                state = invoice.state

            c_specs = [
                ('partner', 1, 40, 'text', invoice.partner_id.name, None, self.aml_cell_style_center),
                ('date_invoice', 1, 20, 'text', time.strftime('%d/%m/%Y', time.strptime(invoice.date_invoice, "%Y-%m-%d")) if invoice.date_invoice else '', None,
                 self.aml_cell_style_center),
                ('number', 1, 20, 'text', invoice.number, None, self.aml_cell_style_center),
                ('reference', 1, 20, 'text', invoice.reference, None, self.aml_cell_style_center),
                ('account', 1, 30, 'text', invoice.account_id.name, None, self.aml_cell_style_center),
                ('date_due', 1, 20, 'text', time.strftime('%d/%m/%Y', time.strptime(invoice.date_due, "%Y-%m-%d")) if invoice.date_due else '', None,
                 self.aml_cell_style_center),
                ('origin', 1, 20, 'text', invoice.origin, None, self.aml_cell_style_center),
                ('residual', 1, 20, 'number', invoice.residual, None, self.aml_cell_style_decimal),
                ('amount_untaxed', 1, 20, 'number', invoice.amount_untaxed, None, self.aml_cell_style_decimal),
                ('amount_total', 1, 25, 'number', invoice.amount_total, None, self.aml_cell_style_decimal),
                ('currency', 1, 10, 'text', invoice.currency_id.symbol, None, self.aml_cell_style_center),
                ('cc_residual', 1, 25, 'number', invoice.cc_residual, None, self.aml_cell_style_decimal),
                ('cc_amount_total', 1, 25, 'number', invoice.cc_amount_total, None, self.aml_cell_style_decimal),
                ('state', 1, 20, 'text', state, None, self.aml_cell_style_center),
            ]

            sum_residual += invoice.residual
            sum_amount_untaxed += invoice.amount_untaxed
            sum_amount_total += invoice.amount_total
            sum_cc_residual += invoice.cc_residual
            sum_cc_amount_total += invoice.cc_amount_total

            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=self.aml_cell_style)

        c_specs = [
            ('partner', 1, 40, 'text', '', None, self.rt_cell_style_right),
            ('date_invoice', 1, 20, 'text', '', None,
             self.rt_cell_style_right),
            ('number', 1, 20, 'text', '', None, self.rt_cell_style_right),
            ('reference', 1, 20, 'text', '', None, self.rt_cell_style_right),
            ('account', 1, 20, 'text', '', None, self.rt_cell_style_right),
            ('date_due', 1, 20, 'text', '', None,
             self.rt_cell_style_right),
            ('origin', 1, 20, 'text', '', None, self.rt_cell_style_right),
            ('residual', 1, 20, 'number', sum_residual, None, self.rt_cell_style_decimal),
            ('amount_untaxed', 1, 20, 'number', sum_amount_untaxed, None, self.rt_cell_style_decimal),
            ('amount_total', 1, 25, 'number', sum_amount_total, None, self.rt_cell_style_decimal),
            ('currency', 1, 10, 'text', '', None, self.rt_cell_style_right),
            ('sum_cc_residual', 1, 25, 'number', sum_cc_residual, None, self.rt_cell_style_decimal),
            ('cc_amount_total', 1, 25, 'number', sum_cc_amount_total, None, self.rt_cell_style_decimal),
            ('state', 1, 20, 'text', '', None, self.rt_cell_style_right),
        ]

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=self.rt_cell_style)

account_invoice_xls('report.account.invoice.list.xls',
              'account.invoice',
              parser=account_invoice_xls_parser)
