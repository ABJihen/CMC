from openerp import models, api
from openerp.osv import fields, osv
from openerp.tools.translate import _
from openerp.exceptions import except_orm
import logging
from datetime import datetime
from dateutil.relativedelta import relativedelta
_logger = logging.getLogger(__name__)


class account_bank_statement(osv.osv):
    _inherit = "account.bank.statement"
    
    
    def close_cash_bank(self, cr, uid, ids=None, context=None):
        now = datetime.now()
        default=now + relativedelta(months=+0, day=1, days=0)
        first_month_date=default.strftime("%m-%d-%Y")      
        today = now.strftime("%m-%d-%Y")
        today_mail=now.strftime("%d-%m-%Y")
        names=''
        #date=now.strftime("%d-%m-%Y")
        #_logger.info('date: %s', date)
        #_logger.info('today: %s', today)
        #_logger.info('first_month_date: %s', first_month_date)
        if first_month_date==today:
            journal_ids=self.pool.get('account.journal').search(cr,uid,[('code','in',['CAISD','CAISR'])])
            if journal_ids:
                statements = self.pool.get('account.bank.statement').search(cr,uid,[('journal_id','in',journal_ids),('state', '=', 'open')], order='date desc', limit=2)
                if statements:
                    statements_id = self.pool.get('account.bank.statement').browse(cr, uid, statements, context=context)
                    for statement in statements_id:
                        names=statement.name
                        #_logger.info("names: %s", names)
                    #self.pool.get('account.bank.statement').button_confirm_cash(cr, uid, statements, context=None)
                        try:
                            self.pool.get('account.bank.statement').button_confirm_cash(cr, uid, statements, context=None)
                        except Exception, e:
                
                            parameter_obj = self.pool.get('ir.config_parameter')
                    
                            param_alert_email_from = parameter_obj.get_param(cr, uid, 'alert_email_from')
                            param_alert_email_to = parameter_obj.get_param(cr, uid, 'alert_email_cash')
                            ir_mail_server=self.pool.get('ir.mail_server')
                            obj = _("[Odoo %s] Notification de fermeture caisse" ) % (str(statement.company_id.name)) 
                            body = _("Hello,")
                            body += "\n\n"  
                            body += _("La caisse %s n'est pas fermee le %s.") % (names, today_mail)
                            body += "\n\n"  
                            body += _("Erreur: %s.") % (e[1]) 
                            body += "\n\n"  
                           
                                           
                            msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_email_to], obj, body,None,None,False)
                            ir_mail_server.send_email(cr, uid, msg,context=context)