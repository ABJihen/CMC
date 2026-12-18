# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#
#    Copyright (c) 2014 Noviat nv/sa (www.noviat.com). All rights reserved.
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

from openerp import models,fields, api, _
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
#from monthdelta import monthdelta
import openerp
import time

class account_move_line(models.Model):
    _inherit = 'account.move.line'

    @api.one
    def get_paiement_slip(self):
        paiement_slip_id= False
        move_id= self.move_id
        if move_id:
            voucher=self.env['account.voucher'].search([('move_id','=',move_id.id)])
            if voucher:
                if voucher.payment_slip_ids:
                    for spli_rel in voucher.payment_slip_ids:
                        if spli_rel.state=='versed':
                            paiement_slip_id=spli_rel.id

        self.payment_slip=paiement_slip_id

    payment_slip = fields.Many2one('payment.slip', compute='get_paiement_slip',store=False, string='Paiement slip')
    date_slip = fields.Date(string='Date', related='payment_slip.date_slip')
    res_partner_bank_id = fields.Many2one('res.partner.bank', string='Bank', related='payment_slip.res_partner_bank_id')
    type_payment_slip = fields.Selection(related='payment_slip.type_payment_slip')
    total = fields.Float(related='payment_slip.total')

    @api.model
    def send_alert(self):
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_from = parameter_obj.get_param('alert_email_from')
        param_mail_alert = parameter_obj.get_param('mail_alert')
        company_name = "_"
        if param_alert_email_from and param_mail_alert:
            company_id = self.env['res.company']._company_default_get()
            if company_id:
                company=self.env['res.company'].browse(company_id)
                company_name=company.name
            compte = parameter_obj.get_param('id.compte.cheque')
            compte_eur = parameter_obj.get_param('id.compte.cheque.eur')
            compte_t = parameter_obj.get_param('id.compte.traite')
            cmpt = []
            cmpt.append(compte)
            cmpt.append(compte_t)
            cmpt.append(compte_eur)

            move_lines=self.env['account.move.line'].search([('account_id.code', 'in', cmpt), ('reconcile_id', '=', False), ('account_id.reconcile', '=', True), ('reconcile_partial_id', '=', False),('date_maturity','<',date.today())], order='journal_id')
            ir_actions_report = self.pool.get('ir.actions.report.xml')
            report_ids = ir_actions_report.search(self._cr, self._uid, [('report_name', '=', 'move.line.list.xls')])
            report = ir_actions_report.browse(self._cr, self._uid, report_ids[0])
            data, format = openerp.report.render_report(self._cr, self._uid, move_lines.ids, report.report_name, {},
                                                        {'lang': 'fr_FR'})
            file_name = _("alert_du_"+str(date.today())+".xls")

            ir_mail_server = self.env['ir.mail_server']
            object = _("Alert Odoo:  " + str (company_name))
            message = _("These move has a date due")
            msg = ir_mail_server.build_email(param_alert_email_from, [param_mail_alert], object, message,None,None,False,[(file_name,data)])
            ir_mail_server.send_email(msg)
        return True

    # override list in custom module to add/drop columns or change order
    @api.model
    def _report_xls_fields(self):
        return [
            'move', 'name', 'date', 'journal', 'period', 'partner', 'account',
            'date_maturity','payment_slip', 'banque_em', 'date_pay', 'debit', 'credit', 'balance',
            'reconcile', 'reconcile_partial', 'analytic_account',
            # 'ref', 'partner_ref', 'tax_code', 'tax_amount',
            # 'amount_residual', 'amount_currency', 'currency_name',
            # 'company_currency', 'amount_residual_currency',
            # 'product', 'product_ref', 'product_uom', 'quantity',
            # 'statement', 'invoice', 'narration', 'blocked',
        ]

    # Change/Add Template entries
    @api.model
    def _report_xls_template(self):
        """
        Template updates, e.g.

        my_change = {
            'move':{
                'header': [1, 20, 'text', _('My Move Title')],
                'lines': [1, 0, 'text', _render("line.move_id.name or ''")],
                'totals': [1, 0, 'text', None]},
        }
        return my_change
        """
        return {}
