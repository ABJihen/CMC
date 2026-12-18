# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _

import logging
_logger = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
from openerp.osv import osv
import time


class account_invoice(models.Model):
    _name = "account.invoice"
    _inherit = ["account.invoice"]
    
    
    def invoice_validate(self):
        res=super(account_invoice, self).invoice_validate()
        if self.type=='out_invoice' and self.partner_id.email_facturation:
            template = self.env.ref('invoice_auto_mail.email_template_auto_invoice', False)
            if template:
                template.send_mail(self.id, force_send=True, raise_exception=True)
                #_logger.info('send_email: %s ', send_email)
                message = _("Invoice sent to: %s") % (self.partner_id.email_facturation)
                self.message_post(body=message)
        return res   



   
    

