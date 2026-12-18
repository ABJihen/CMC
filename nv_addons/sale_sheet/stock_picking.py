# -*- coding: utf-8 -*-
import sys
reload(sys)
sys.setdefaultencoding('utf-8')
from openerp import tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _
from openerp.osv import expression,osv
import logging
_log = logging.getLogger(__name__)




class StockPicking(models.Model):
    _inherit = "stock.picking"
       
       
    @api.multi
    def block_check_limit(self):
        if not self.check_limit():
            raise except_orm(_('Credit Over Limits or partner blocked!'), _('Can not confirm picking move,  !\nCheck Partner Accounts or Credit Limits !'))
            return False 
        else:        
            if not self.check_sheet():
                raise except_orm(_('Sale sheet not validated!'), _('Can not confirm picking move,  !\nCheck the related sheets related to this move !'))
                return False 
            else:
                return True     
    
    
    @api.multi        
    def check_sheet(self):
        parameter_obj = self.env['ir.config_parameter']
        classes = parameter_obj.get_param('sheet_categories') and parameter_obj.get_param('sheet_classes').encode('ascii').split(',')
        categories = parameter_obj.get_param('sheet_categories') and parameter_obj.get_param('sheet_categories').encode('ascii').split(',')
        price = parameter_obj.get_param('sheet_price') and parameter_obj.get_param('sheet_price') 
        if not categories and not price:
            raise except_orm(_('Error'), _('No parameter configurated !'))
        if self.picking_type_code=='outgoing' and 'ret' not in self.name:
            for line in self.move_lines:  
                if line.procurement_id.sale_line_id.product_id.classe.name in classes \
                and line.procurement_id.sale_line_id.product_id.categ_id.name not in categories \
                and float(line.procurement_id.sale_line_id.price_unit) >= float(price) \
                and  line.procurement_id.sale_line_id.valid==False \
                and line.product_confirmed_qty>0:
                    return False
        return True

       
    
