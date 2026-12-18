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

class not_declared_invoices_wizard(models.TransientModel):
    _name = 'not.declared.invoices.wizard'
    _description = 'not_declared_invoices_wizard'
    
    from_date = fields.Date('From',default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To', default= time.strftime('%Y-12-31'))
    type_declaration = fields.Selection([('fin_mois', 'Fin du mois'),('directe', 'Directe')], string='Type de declaration')
    refund = fields.Boolean('With Refunds')

    @api.multi
    def action_open_window(self):
       
                       
        domain = []
        _logger.info('from_date: %s', self.from_date)
        _logger.info('to_date: %s', self.to_date)
        _logger.info('type_declaration: %s', self.type_declaration)
        _logger.info('refund: %s', self.refund)
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date)) 
        
        if (self.type_declaration=='fin_mois'):
            domain.append(('type_declaration','ilike','fin'))            
        else:
            if (self.type_declaration=='directe'):
                domain.append(('type_declaration','ilike','directe'))
            else:
                domain.append(('type_declaration','not ilike','declaration'))
        if (not self.refund):
            domain.append(('amount_total','>',0))
            
        '''if (self.classe):
            domain.append(('classe','=',self.classe.id))  '''                                  
            
        return {
            'name': _('Not Declared Invoices'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model':'not.declared.invoices',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
            
        }


