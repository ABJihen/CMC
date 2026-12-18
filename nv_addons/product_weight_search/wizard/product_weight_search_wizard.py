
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
from openerp.exceptions import Warning
from datetime import date
from dateutil.relativedelta import relativedelta
from datetime import datetime
import json
import logging
_logger = logging.getLogger(__name__)

class product_weight_search_wizard(models.TransientModel):

    _name = 'product.weight.search.wizard'
    _description = "Product Search By Weight Wizard"


    weight = fields.Float('Poids', required=True)
    class_id = fields.Many2one('product.category', 'Class' )
    categ_id= fields.Many2one('product.category', 'Category')
    
  


    @api.multi
    def show(self):

        domain = []
        
        parameter_obj = self.env['ir.config_parameter']
        seuil = parameter_obj.get_param('seuil_poids')       
        _logger.info("seuil %s",seuil)
        
        cseuil=(float(seuil) * float(self.weight))/100
        _logger.info("cseuil %s",cseuil)
        
        seuil_min=self.weight - cseuil
        _logger.info("seuil_min %s",seuil_min)
        
        seuil_max=self.weight + cseuil
        _logger.info("seuil_max %s",seuil_max)
        
        #domain =[('weight_net','>=',seuil_min),('weight_net','<=',seuil_max)]
        #_logger.info("domain %s",domain)
        if self.class_id:
            #domain.append(('weight_net', '=', float(self.weight)))
            domain.append(('classe','=',self.class_id.id))
            
        if self.categ_id:
            #domain.append(('weight_net', '=', float(self.weight)))
            domain.append(('categ_id','=',self.categ_id.id))
            
        if self.weight:
            #domain.append(('weight_net', '=', float(self.weight)))
            domain.append(('weight_net','>=',seuil_min))
            domain.append(('weight_net','<=',seuil_max))

        _logger.info("domain %s",domain)

        return {
            'name': _('Recherche Article Par Poids'),
            'view_type': 'form',
            "view_mode": 'kanban,tree,form',
            'res_model': 'product.template',
            'type': 'ir.actions.act_window',
            'domain': domain,
            'view_id': False,
            'search_view_id': False
        }
        
        
    