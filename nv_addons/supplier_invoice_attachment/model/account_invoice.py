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

    PURCHASE_TYPE_SELECTION = ['Exploitation','Insured','Transport','Various Consumption']

    #data_file = fields.Binary(string="Fichier", required=True)
    file_id= fields.Many2many('ir.attachment','attachment_rel','pro_id','attach_id', limit=2, string='Attachment',)
    
    
    def invoice_validate(self):
        parameter_obj = self.env['ir.config_parameter']
        types=[x.encode('ascii') for x in parameter_obj.get_param('invoice_purchase_type').split(',')]
        if self.type in  ('in_invoice','in_refund'):
            sqlstr = """ SELECT  o.purchase_type         
                            FROM purchase_invoice_rel p 
                            LEFT JOIN purchase_order o ON o.id=p.purchase_id   
                            WHERE p.invoice_id= %s 
                    """
            self.env.cr.execute(sqlstr, (self.id,))
            orders = self.env.cr.fetchone()
            if orders and len(orders)>=1:
                for o in orders: 
                    if self.PURCHASE_TYPE_SELECTION[o-1] in types and len(self.file_id)==0:
                        raise osv.except_osv(_('Error!'), _('You must attach the supplier invoice in the scanned invoice field'))
        res=super(account_invoice, self).invoice_validate()
        return res



   
    

