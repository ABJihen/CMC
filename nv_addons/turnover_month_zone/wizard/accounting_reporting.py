# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

import time
from openerp import models, tools, fields, api, _
from openerp.tools.translate import _
import logging
_logger = logging.getLogger(__name__)

class turnover_area(models.TransientModel):
    _name = 'turnover.area'
    _description = 'Turnover By Month By Zone'
    
    name = fields.Char('Nom', required=True)
    

class turnover_month_zone(models.TransientModel):
    _name = 'turnover.month.zone'
    _description = 'Turnover By Month By Zone'
    
    from_date = fields.Date('From',default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To', default= time.strftime('%Y-12-31'))
    zone= fields.Many2many('turnover.area', string='Zones')

    @api.multi
    def action_open_window(self):
       
                       
        domain = []
        zones=[]
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date)) 
        if (self.zone):
            for z in self.zone:
                zones.append(z.name.encode('utf_8'))
            domain.append(('zone','in',zones)) 
        _logger.info("domain %s", domain)   
        return {
            'name': _('Turnover By Month By Month'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model':'report.month.turnover.zone',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
            
        }



