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


    

class transit_report_wizard(models.TransientModel):
    _name = 'transit.report.wizard'
    
    
    partner_id = fields.Many2one('res.partner',string='Partner', domain="[('customer','=','True')]")
    resident = fields.Selection([('R','Resident'),('N','Non Resident')],string='Resident',)
    all = fields.Boolean('Tous les Bls')

    @api.multi
    def action_open_window(self):
       
                       
        domain = []
        if (self.partner_id):
            domain.append(('partner_id','=',self.partner_id.id))
        if(self.resident):
            if(self.resident=='R'):    
                domain.append(('resident','ilike',self.resident))
            elif(self.resident=='N'):
                domain.append(('resident','ilike',self.resident)) 
        _logger.info("domain: %s", domain)
        if self.all: 
         
            return {
                'name': _('DATE LIMITE DECLARATION'),
                'view_type': 'form',
                'view_mode': 'tree,calendar',
                'res_model':'report.transit.all',
                'domain': domain,
                'type': 'ir.actions.act_window',
                'Target': 'menu' ,
                'view_id': False,
                'search_view_id': False,
                
            }
        else:         
            return {
                'name': _('DATE LIMITE DECLARATION'),
                'view_type': 'form',
                'view_mode': 'tree,calendar',
                'res_model':'report.transit.first',
                'domain': domain,
                'type': 'ir.actions.act_window',
                'Target': 'menu' ,
                'view_id': False,
                'search_view_id': False,
                
            }



