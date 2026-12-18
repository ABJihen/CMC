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


class stock_picking_incoming(models.Model):
    _inherit = "stock.picking"
    _order = "id desc"
 

    @api.model
    def send_alert_not_invoiced_incoming(self):
        _logger.info('send_alert_not_invoiced_incoming')
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_from = parameter_obj.get_param('alert_email_from')
        param_alert_email_to = parameter_obj.get_param('not_invoiced_incoming_alert_email_to')
        months = ["Janvier", u"Février", "Mars", "Avril", "Mai", "Juin", "Juillet", u"Août", "Septembre", "Octobre","Novembre",u"Décembre"]
        company_name = "_"
        if param_alert_email_to:
            company_id = self.env['res.company']._company_default_get()
            if company_id:
                company = self.env['res.company'].browse(company_id)
                company_name = company.name

            _logger.info('FACTURES: %s', date(date.today().year,date.today().month - 1, 1).isoformat())
            _logger.info('FACTURES: %s',(date(date.today().year,date.today().month , 1) - timedelta(days=1)).isoformat())
            pickings = self.env['stock.picking'].search([('date_done','>=', date(date.today().year,date.today().month - 1, 1).isoformat()), 
                                                         ('date_done','<=', (date(date.today().year,date.today().month, 1) - timedelta(days=1)).isoformat()),
                                                         ('state', '=', 'done'), 
                                                         ('invoice_state', '=', '2binvoiced')],order="date_done, name" )
            _logger.info('FACTURES: %s', pickings)
            pickings_ids = []
            if pickings:
                for picking in pickings:
                    if (picking.picking_type_code=='incoming' and 'E' in picking.name):
                        pickings_ids.append(picking.id)
                        #_logger.info('FACTURES: %s - %s', picking.name, picking.picking_type_code)
                ir_actions_report = self.pool.get('ir.actions.report.xml')
                report_ids = ir_actions_report.search(self._cr, self._uid, [('report_name', '=', 'not.invoiced.pickings.incoming')])
                report = ir_actions_report.browse(self._cr, self._uid, report_ids[0])
                data, format = openerp.report.render_report(self._cr, self._uid, pickings_ids, report.report_name, {},
                                                            {'lang': 'fr_FR'})
                #_logger.info('DATA: %s', data)
                file_name = _("not_invoiced_pickings_receipt_")+str((date.today()-relativedelta(months=1)).strftime('%m-%Y'))+".xls"
                #_logger.info('FILE NAME: %s', file_name)
                ir_mail_server = self.env['ir.mail_server']
                #_logger.info('MAIL SERVER: %s', months[(date.today()- relativedelta(months=1)).month-1])
                object = _("[Odoo %s] Alerte BR non facturé") % (str(company_name))
                message = _("Hello,")
                message += "\n"
                message += _("vous trouverez ci-joint le relevé qui contient la liste des bons de réceptions non facturés pour %s.") %(str(months[(date.today()- relativedelta(months=1)).month-1]))
                msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_email_to], object, message,None,None,False,[(file_name,data)])
                #_logger.info('MSG: %s', msg)
                ir_mail_server.send_email(msg)

        return True

        

