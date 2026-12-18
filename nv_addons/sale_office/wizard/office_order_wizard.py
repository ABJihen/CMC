# -*- coding: utf-8 -*-

from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp
import time
import logging
_logger = logging.getLogger(__name__)

# class transit_cmc(models.Model):
#     _name = 'transit_cmc.transit_cmc'

#     name = fields.Char()


class office_order_wizard(models.TransientModel):
    _name = 'office.order.wizard'
    _description = 'office_order_wizard'
    
        
    
    from_date = fields.Date('From',default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To',default= time.strftime('%Y-12-31'))

    @api.multi
    def action_open_window(self):
        domain = []
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date))            
                               
        return {
            'name': _('REPORT OFFICE ORDER'),
            'view_type': 'form',
            'view_mode': 'tree',
            'res_model':'report.office.order',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }
        
   