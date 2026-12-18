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


class report_pickings_turnover_wizard(models.TransientModel):
    _name = 'report.pickings.turnover.wizard'
    _description = 'Picking Sales'
    
    from_date = fields.Date('From',default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To', default= time.strftime('%Y-12-31'))
    categ_id = fields.Many2one('product.category','Category' )
    classe = fields.Many2one('product.category','Classe',domain="[('classe','=','True')]")

    @api.multi
    def action_open_window(self):
       
                       
        domain = []
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date)) 
        if (self.categ_id):
            domain.append(('categ_id','=',self.categ_id.id))
        if (self.classe):
            domain.append(('classe','=',self.classe.id))                                    
            
        return {
            'name': _('Category Turnover (BL)'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model':'report.pickings.turnover',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
            
        }


