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

_ir_translation_name = 'bank.engagment.list.xls'

class bank_engagment_xls_parser(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(bank_engagment_xls_parser, self).__init__(
            cr, uid, name, context=context)
        self.localcontext.update({
            'datetime': datetime,
        })

class bank_engagment_xls(report_xls):

    def __init__(self, name, table, rml=False, parser=False, header=True,
                 store=False):
        super(bank_engagment_xls, self).__init__(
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
        report_name = "Engagements bancaires"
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
            ('sequence', 1, 20, 'text', 'N° engagement', None, self.rh_cell_style_center),
            ('type_operation', 1, 20, 'text', "Type d'opération", None, self.rh_cell_style_center),
            ('ccb_number', 1, 50, 'text', 'Compte Bancaire', None, self.rh_cell_style_center),
            ('beneficiary', 1, 50, 'text', 'Bénéficiaire', None, self.rh_cell_style_center),
            ('reference', 1, 20, 'text', "Réf Dossier", None, self.rh_cell_style_center),
            ('initial_date', 1, 20, 'text', "Date de départ", None, self.rh_cell_style_center),
            ('application_date', 1, 20, 'text', "Date d'application", None, self.rh_cell_style_center),
            ('due_date', 1, 20, 'text', "Date d'échéance", None, self.rh_cell_style_center),
            ('maturity', 1, 20, 'text', "Maturité (jours)", None, self.rh_cell_style_center),
            ('amount', 1, 20, 'text', "Montant", None, self.rh_cell_style_center),
            ('currency', 1, 10, 'text', 'Devise', None, self.rh_cell_style_center),
            ('cc_amount', 1, 20, 'text', "Montant (TND)", None, self.rh_cell_style_center),
            ('state', 1, 20, 'text', 'État', None, self.rh_cell_style_center),
        ]

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(
            ws, row_pos, row_data, row_style=self.rh_cell_style,
            set_column_size=True)
        ws.set_horz_split_pos(row_pos)

        for bank_engagment in objects:

            if bank_engagment.type_operation == 'financial_export':
                type_operation = 'Préfinancement export'
            elif bank_engagment.type_operation == 'cmt':
                type_operation = 'CMT'
            elif bank_engagment.type_operation == 'consolidation':
                type_operation = 'Consolidation'
            elif bank_engagment.type_operation == 'loan':
                type_operation = 'Loan'
            elif bank_engagment.type_operation == 'financial_currency':
                type_operation = 'Financement en devise'
            elif bank_engagment.type_operation == 'credit_letter':
                type_operation = 'Lettre de crédit'
            elif bank_engagment.type_operation == 'aval':
                type_operation = 'AVAL'
            else:
                type_operation = bank_engagment.type_operation


            if bank_engagment.state == 'draft':
                state = 'Brouillon'
            elif bank_engagment.state == 'validated':
                state = 'Validé'
            elif bank_engagment.state == 'paid':
                state = 'Payé'
            elif bank_engagment.state == 'unpaid':
                state = 'Impayé'
            elif bank_engagment.state == 'renew':
                state = 'Renouvelé'
            elif bank_engagment.state == 'cancel':
                state = 'Annulé'
            else:
                state = bank_engagment.state


            c_specs = [
                ('sequence', 1, 20, 'text', bank_engagment.sequence, None, self.aml_cell_style_center),
                ('type_operation', 1, 20, 'text', type_operation, None,
                 self.aml_cell_style_center),
                ('ccb_number', 1, 50, 'text', bank_engagment.ccb_number.name_get()[0][1] if bank_engagment.ccb_number else '', None, self.aml_cell_style_center),
                ('beneficiary', 1, 50, 'text', bank_engagment.beneficiary.name, None, self.aml_cell_style_center),
                ('reference', 1, 20, 'text', bank_engagment.reference, None,
                 self.aml_cell_style_center),
                ('initial_date', 1, 20, 'text', time.strftime('%d/%m/%Y', time.strptime(bank_engagment.initial_date, "%Y-%m-%d")) if bank_engagment.initial_date else '', None, self.aml_cell_style_center),
                ('application_date', 1, 20, 'text', time.strftime('%d/%m/%Y', time.strptime(bank_engagment.application_date, "%Y-%m-%d")) if bank_engagment.application_date else '', None, self.aml_cell_style_center),
                ('due_date', 1, 20, 'text', time.strftime('%d/%m/%Y', time.strptime(bank_engagment.due_date, "%Y-%m-%d")) if bank_engagment.due_date else '', None, self.aml_cell_style_center),
                ('maturity', 1, 20, 'number', bank_engagment.maturity, None, self.aml_cell_style_center),
                ('amount', 1, 20, 'number', bank_engagment.amount, None, self.aml_cell_style_decimal),
                ('currency', 1, 10, 'text', bank_engagment.currency_id.symbol, None, self.aml_cell_style_center),
                ('cc_amount', 1, 20, 'number', bank_engagment.cc_amount, None, self.aml_cell_style_decimal),
                ('state', 1, 20, 'text', state, None, self.aml_cell_style_center),
            ]

            row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
            row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=self.aml_cell_style)

bank_engagment_xls('report.bank.engagment.list.xls',
              'bank.engagment',
              parser=bank_engagment_xls_parser)
