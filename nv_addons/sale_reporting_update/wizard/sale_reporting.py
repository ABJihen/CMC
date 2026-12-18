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
import datetime
from openerp import models, tools, fields, api, _
from openerp.tools.translate import _
from openerp.exceptions import Warning
import logging
_logger = logging.getLogger(__name__)
import json



class order_customer_analysis(models.TransientModel):
    _inherit = 'order.customer.analysis'
    _description = 'Order Customer Analysis'
         
    
    appro = fields.Boolean('Appro Fields')

    @api.multi
    def action_open_window(self):
        """
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: the ID or list of IDs if we want more than one

            @return:
        """
        
        context = self._context
        if self.appro:
            _logger.info('APPRO 1: %s', self.appro)
            if self._context.get('comptoir') == 0:
                self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('order.customer.analysis.form.inherit', 'form'))
            else:
                self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('order.customer.comptoir.analysis.form.inherit', 'form'))
    
            view_res2 = self.env.cr.fetchone()[0]          
            if self._context.get('comptoir') == 0:
                self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('order.customer.analysis.tree', 'tree'))
            else:
                self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('order.customer.comptoir.analysis.tree', 'tree'))

            view_res = self.env.cr.fetchone()[0]      
        else:
            _logger.info('APPRO 2: %s', self.appro)
            if self._context.get('comptoir') == 0:
                self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('order.customer.analysis.form.inherit', 'form'))
            else:
                self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('order.customer.comptoir.analysis.form.inherit', 'form'))
    
            view_res2 = self.env.cr.fetchone()[0]          
            if self._context.get('comptoir') == 0:
                self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('order.customer.analysis.tree1', 'tree'))
            else:
                self.env.cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('order.customer.comptoir.analysis.tree1', 'tree'))

            view_res = self.env.cr.fetchone()[0]   
     
        if self.from_date:
            self = self.with_context(date_from = self.from_date)
        if self.to_date:
            self = self.with_context(date_to = self.to_date)

        if self.sale_not_sold:
            if self.cancel_instance:
                domain = [('picking_id.backorder_id', '=', False), ('picking_id.picking_type_code', '=', 'outgoing'),
                          ('picking_id.state', 'not in', ('cancel', 'done')), ('state', 'not in', ('cancel', 'done'))]
            else:
                domain = [('picking_id.backorder_id', '=', False), ('picking_id.picking_type_code', '=', 'outgoing'),
                          ('picking_id.state', 'not in', ('cancel', 'done')), ('state', 'not in', ('cancel', 'done')),
                          ('state', '!=', 'cancel')]

        else:
            if self.cancel_instance:
                domain = [('picking_id.backorder_id', '!=', False), ('picking_id.picking_type_code', '=', 'outgoing'),
                          ('picking_id.state', 'not in', ('cancel', 'done'))]
            else:
                domain = [('picking_id.backorder_id', '!=', False), ('picking_id.picking_type_code', '=', 'outgoing'),
                          ('picking_id.state', 'not in', ('cancel', 'done')), ('state', '!=', 'cancel')]
        if self.bl_global:
            domain = [('picking_id.backorder_id', '!=', False), ('picking_id.picking_type_code', '=', 'outgoing'),
                      ('state', '=', 'cancel'), ('ref_bl_global','!=',False)]

        if(self.partner_id):    
            domain.append(('partner_id','=',self.partner_id.id))  
            
        if(self.categ_id): 
            categ_obj=self.env['product.category']
            categ_ids = categ_obj.search([('parent_id','child_of',[self.categ_id.id])],order="id")  
            domain.append(('categ_id','in',categ_ids.ids)) 
            
        if (self.product_id):
            domain.append(('product_id','=',self.product_id.id))

        if(self.supplier_id):
            domain.append(('supplier_id','=',self.supplier_id.id))

        if(self.contact_id):
            domain.append(('contact_id','=',self.contact_id.id))



        if(self.from_date): 
            domain.append(('date_write','>=',self.from_date))               
        if(self.to_date): 
            domain.append(('date_write','<=',self.to_date))  



        return {
            'name': _('Follow Reliqaut'),
            'view_type': 'form',
            "view_mode": 'tree',
            'res_model':'stock.move',
            'type': 'ir.actions.act_window',     
            'domain': domain,
            'views':[(view_res,'tree'), (view_res2,'form')],
            'view_id': False,
            'search_view_id': False
        }

    




