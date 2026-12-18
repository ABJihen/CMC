# -*- coding: utf-8 -*-

from openerp import models, fields, api
from openerp.osv import osv
from openerp.tools.translate import _
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp.osv import expression,osv
from dateutil.relativedelta import relativedelta
from datetime import date, timedelta
import openerp
import logging
_logger = logging.getLogger(__name__)


class account_invoice(models.Model):
    _inherit = "account.invoice"
    _order = "id desc"
 

    @api.model
    def send_alert_customer_invoices_rs(self):
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_from = parameter_obj.get_param('alert_email_from')
        param_alert_email_to = parameter_obj.get_param('open_customer_invoices_rs_alert_email_to')
        company_name = "_"
        if param_alert_email_to:
            company_id = self.env['res.company']._company_default_get()
            if company_id:
                company = self.env['res.company'].browse(company_id)
                company_name = company.name

            months_before_invoice_date = parameter_obj.get_param('open_customer_invoices_rs_alert') if parameter_obj.get_param('open_customer_invoices_rs_alert') else 1

            invoices = self.env['account.invoice'].search([('date_invoice','>=', date(date.today().year - 1, 1, 1).isoformat()), ('state', '=', 'open'), ('type', '=', 'out_invoice'),('cc_amount_total',">","1000")])
            #_logger.info('FACTURES: %s', invoices)
            invoice_ids = []
            if invoices:
                for invoice in invoices:
                    if invoice.amount_total > invoice.residual:
                        #_logger.info("FACTURE: %s", invoice.id)
                        #_logger.info("PAYMENTS: %s", invoice.date_invoice)
                        rs=False
                        for payment in invoice.payment_ids:
                            #_logger.info("PAYMENTS: %s", payment.journal_id.code)
                            if 'RS' in payment.journal_id.code or 'R/S' in payment.journal_id.code or 'RAS' in payment.journal_id.code:
                                rs=True
                        if not rs:
                            invoice_ids.append(invoice.id)
                _logger.info('FACTURES: %s', invoice_ids)
                ir_actions_report = self.pool.get('ir.actions.report.xml')
                report_ids = ir_actions_report.search(self._cr, self._uid, [('report_name', '=', 'account.invoice.rs.list.xls')])
                report = ir_actions_report.browse(self._cr, self._uid, report_ids[0])
                data, format = openerp.report.render_report(self._cr, self._uid, invoice_ids, report.report_name, {},
                                                            {'lang': 'fr_FR'})
                #_logger.info('DATA: %s', data)
                file_name = _("open_customer_invoices_alert_rs_")+str(date.today())+".xls"
                #_logger.info('FILE NAME: %s', file_name)
                ir_mail_server = self.env['ir.mail_server']
                #_logger.info('MAIL SERVER: %s', ir_mail_server)
                object = _("[Odoo %s] Alert for open invoices withount rs") % (str(company_name))
                message = _("Hello,")
                message += "\n"
                message += _("You will find attached the statement that contains the list of open invoices without enregistred rs.")
                msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_email_to], object, message,None,None,False,[(file_name,data)])
                #_logger.info('MSG: %s', msg)
                ir_mail_server.send_email(msg)

        return True

    '''def read(self, cr, uid, ids, fields=None, context=None, load='_classic_read'):
            if context is None:
                context = {}
            res1=uid
            res2=ids
            return super(HR, self).read(cr, uid,  ids, fields=fields, context=context, load=load)'''
        

