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

#_ir_translation_name = 'customer.payment.allocations.xls'


class customer_payment_allocations_xls_parser(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(customer_payment_allocations_xls_parser, self).__init__(
            cr, uid, name, context=context)
        self.localcontext.update({
            'datetime': datetime,
        })


class customer_payment_allocations_xls(report_xls):

    def __init__(self, name, table, rml=False, parser=False, header=True,
                 store=False):
        super(customer_payment_allocations_xls, self).__init__(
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
        report_name = _("Affectations des paiements clients")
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
            ('date', 1, 20, 'text', _('Date'), None, self.rh_cell_style_center),
            ('customer', 1, 30, 'text', _('Client'), None, self.rh_cell_style_center),
            ('reference', 1, 30, 'text', _('Réference'), None, self.rh_cell_style_center),
            ('method_payment', 1, 30, 'text', _('Methode de paiement'), None, self.rh_cell_style_center),
            ('payment_amount', 1, 20, 'text', _('Montant payé'), None, self.rh_cell_style_center),
            ('payment_slip', 1, 20, 'text', _('Numéro de bordereau'), None, self.rh_cell_style_center),
            ('payment_slip_bank', 1, 20, 'text', _("Banque d'émetteur"), None, self.rh_cell_style_center),
            ('payment_slip_date', 1, 20, 'text', _('Date de bordereau'), None, self.rh_cell_style_center),
            ('payment_slip_type', 1, 20, 'text', _('Type de bordereau'), None, self.rh_cell_style_center),
            ('payment_slip_total', 1, 20, 'text', _('Total de bordereau'), None, self.rh_cell_style_center),
            ('invoice', 1, 20, 'text', _('Facture'), None, self.rh_cell_style_center),
            ('titre', 1, 20, 'text', _('Titre'), None, self.rh_cell_style_center),
            ('amount', 1, 25, 'text', _('Montant en devise société'), None, self.rh_cell_style_center),
            ('amount_in_invoice_currency', 1, 25, 'text', _('Montant en devise facture'), None, self.rh_cell_style_center),
        ]

        row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
        row_pos = self.xls_write_row(
            ws, row_pos, row_data, row_style=self.rh_cell_style,
            set_column_size=True)
        ws.set_horz_split_pos(row_pos)

        for payment in objects:
            c_specs = [
                ('date', 1, 20, 'text', time.strftime('%d/%m/%Y', time.strptime(payment.date, "%Y-%m-%d")), None,
                 self.aml_cell_style_center),
                ('customer', 1, 30, 'text', payment.partner_id.name, None, self.aml_cell_style_center),
                ('reference', 1, 30, 'text', payment.reference, None, self.aml_cell_style_center),
                ('method_payment', 1, 20, 'text', payment.journal_id.name, None, self.aml_cell_style_center),
                ('payment_amount', 1, 20, 'number', payment.amount, None, self.aml_cell_style_decimal),
            ]

            payment_slips = payment.payment_slip_ids
            if payment_slips:
                for payment_slip in payment_slips:

                    if payment_slip.type_payment_slip == 'cashing_check':
                        type_payment_slip = 'Versement Chèque'
                    elif payment_slip.type_payment_slip == 'cashing_bill':
                        type_payment_slip = 'Versement Traite'
                    elif payment_slip.type_payment_slip == 'discounting_bill':
                        type_payment_slip = 'Escompte Traite'
                    else:
                        type_payment_slip = ''

                    c_specs += [
                        ('payment_slip', 1, 20, 'text', payment_slip.slip_no, None, self.aml_cell_style_center),
                        ('payment_slip_bank', 1, 20, 'text', payment_slip.res_partner_bank_id.name_get()[0][1] if payment_slip.res_partner_bank_id else '', None, self.aml_cell_style_center),
                        ('payment_slip_date', 1, 20, 'text', time.strftime('%d/%m/%Y', time.strptime(payment_slip.date_slip, "%Y-%m-%d")) if payment_slip.date_slip else '', None, self.aml_cell_style_center),
                        ('payment_slip_type', 1, 20, 'text', type_payment_slip, None, self.aml_cell_style_center),
                        ('payment_slip_total', 1, 20, 'number', payment_slip.total, None, self.aml_cell_style_decimal),
                    ]
            else:
                c_specs += [
                    ('payment_slip', 1, 20, 'text', '', None, self.aml_cell_style_center),
                    ('payment_slip_bank', 1, 20, 'text', '', None, self.aml_cell_style_center),
                    ('payment_slip_date', 1, 20, 'text', '', None, self.aml_cell_style_center),
                    ('payment_slip_type', 1, 20, 'text', '', None, self.aml_cell_style_center),
                    ('payment_slip_total', 1, 20, 'text', '', None, self.aml_cell_style_center),
                ]

            sqlstr = """
                        SELECT 	 account_invoice.number as invoice_number, 
                                 CASE
                                   WHEN account_invoice.transit_titre_id IS NOT NULL THEN transit_titre.name
                                   ELSE null
                                 END AS transit_titre_number,                        
                                 account_voucher_line.amount as amount, 
                                 account_voucher_line.amount/account_invoice.sale_rate as cc_amount
                        FROM account_voucher_line, account_move_line, account_move, account_invoice left join transit_titre on account_invoice.transit_titre_id = transit_titre.id
                        WHERE account_voucher_line.voucher_id = %s
                        and account_voucher_line.type = 'cr' 
                        and account_voucher_line.amount > 0
                        and account_voucher_line.move_line_id = account_move_line.id
                        and account_move_line.move_id = account_move.id
                        and account_move.id = account_invoice.move_id
            """
            self.cr.execute(sqlstr, (payment.id,))

            i = 1
            for line in self.cr.fetchall():
                if i > 1:
                    c_specs = [
                        (
                        'date', 1, 20, 'text', '', None,
                        self.aml_cell_style_center),
                        ('customer', 1, 30, 'text', '', None, self.aml_cell_style_center),
                        ('reference', 1, 30, 'text', '', None, self.aml_cell_style_center),
                        ('method_payment', 1, 30, 'text', '', None, self.aml_cell_style_center),
                        ('payment_amount', 1, 20, 'text', '', None, self.aml_cell_style_center),
                        ('payment_slip', 1, 20, 'text', '', None, self.aml_cell_style_center),
                        ('payment_slip_bank', 1, 20, 'text', '', None, self.aml_cell_style_center),
                        ('payment_slip_date', 1, 20, 'text', '', None, self.aml_cell_style_center),
                        ('payment_slip_type', 1, 20, 'text', '', None, self.aml_cell_style_center),
                        ('payment_slip_total', 1, 20, 'text', '', None, self.aml_cell_style_center),
                    ]

                c_specs += [
                    ('invoice', 1, 20, 'text', line[0], None,
                     self.aml_cell_style_center),
                    ('titre', 1, 20, 'text', str(line[1]) if line[1] else '', None, self.aml_cell_style_center),
                    ('amount', 1, 25, 'number', float(line[2]), None, self.aml_cell_style_decimal),
                    ('amount_in_invoice_currency', 1, 25, 'number', float(line[3]), None, self.aml_cell_style_decimal),
                ]

                i += 1

                row_data = self.xls_row_template(c_specs, [x[0] for x in c_specs])
                row_pos = self.xls_write_row(ws, row_pos, row_data, row_style=self.aml_cell_style)

customer_payment_allocations_xls('report.customer.payment.allocations.xls',
              'account.voucher',
              parser=customer_payment_allocations_xls_parser)
