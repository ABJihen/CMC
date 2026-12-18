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
import openerp.addons.decimal_precision as dp
import dateutil.parser
from datetime import datetime

class stock_analysis(models.TransientModel):
    _name = 'stock.analysis'
    _description = 'Stock Analysis'

    default_code=fields.Char(string='Default Code', size=16)
    partner_id=fields.Many2one('res.partner', string='Partner')
    product_id=fields.Many2one('product.product', string='Product')
    categ_id=fields.Many2one('product.category', string='Product Category')
    classe_categ_id=fields.Many2one('product.category', string='Product Classe')
    product_brand_id=fields.Many2one('product.brand', string='Product Brand')
    loc_rack=fields.Char(string='Rack', size=16)
    stock_zero=fields.Boolean(string='Exclude Stock Zero/Negative', help="Product width stock zero or negative.")
    stock_negative=fields.Boolean(string='Stock Negative', help="Product width negative stock.")
    stock_repture=fields.Boolean(string='Stock Repture', help="product width repture in stock.")
    product_not_sold=fields.Boolean(string='Product not Sold', help="product width repture in stock.")
    from_date=fields.Date(string='From')
    to_date=fields.Date(string='To')
    date_stk=fields.Date(string='Date Au', default=fields.Date.context_today)

    @api.multi
    def action_open_window(self):
        context = self._context

        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('stock.analysis.graph', 'graph'))
        view_res2 = self._cr.fetchone()[0]
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('stock.analysis.tree', 'tree'))
        view_res = self._cr.fetchone()[0]

        if self.from_date:
            self = self.with_context(date_from=self.from_date)
        if self.to_date:
            self = self.with_context(date_to=self.to_date)
        if self.date_stk:
            self = self.with_context(date_stk=self.date_stk)

        domain = []

        if (self.default_code):
            domain.append(('default_code', '=ilike', self.default_code + '%'))

        if (self.partner_id):
            partner_name = self.env['res.partner'].browse(self.partner_id.id).name
            domain.append(('product_tmpl_id.seller_ids', '=', partner_name))

        if (self.loc_rack):
            domain.append(('product_tmpl_id.loc_rack', '=', self.loc_rack))

        if (self.product_id):
            domain.append(('id', '=', self.product_id.id))

        if (self.categ_id):
            categ_obj = self.env['product.category']
            categ_ids = categ_obj.search([('parent_id', 'child_of', [self.categ_id.id])], order="id")
            domain.append(('product_tmpl_id.categ_id', 'in', categ_ids.ids))

        if (self.classe_categ_id):
            domain.append(('product_tmpl_id.classe', '=', self.classe_categ_id.id))

        if (self.product_brand_id):
            domain.append(('product_tmpl_id.product_brand_id', '=', self.product_brand_id.id))

        if (self.stock_zero):
            domain.append(('product_tmpl_id.qty_available', '>', 0.0))

        if (self.stock_negative):
            domain.append(('product_tmpl_id.qty_available', '<', 0.0))

        if (self.product_not_sold):
            domain.append(('product_qty_out', '=', 0.0))

        if (self.stock_repture):
            domain.append(('product_qty_out', '>', 0.0))
            domain.append(('product_tmpl_id.qty_available', '<=', 0.0))

        return {
            'name': _('Stock Status'),
            'context': context,
            'view_type': 'form',
            'view_mode': 'tree,graph',
            'res_model': 'product.product',
            'type': 'ir.actions.act_window',
            'domain': domain,
            'views': [(view_res, 'tree'), (view_res2, 'graph')],
            'view_id': False,
            'search_view_id': False,
        }

    @api.multi
    def print_report(self):
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'stock_reporting.stock_value_category',
        }

class move_analysis(models.TransientModel):
    _name = 'move.analysis'
    _description = 'Move Analysis'

    default_code=fields.Char(string='Default Code', size=16)
    partner_id=fields.Many2one('res.partner', string='Partner')
    state_id=fields.Many2one('res.country.state', string='State')        
    product_id=fields.Many2one('product.product', string='Product')
    categ_id=fields.Many2one('product.category', string='Product Category')
    product_brand_id=fields.Many2one('product.brand', string='Product Brand')
    loc_rack=fields.Char(string='Rack', size=16)     
    from_date=fields.Date(string='From')
    to_date=fields.Date(string='To', default=fields.Date.context_today)
    purchase=fields.Boolean(string='Purchase', help="Incomming Product")
    sale=fields.Boolean(string='Sale', help="Deliver Product")
    bl=fields.Boolean(string='On BL')
    bl_invoice=fields.Boolean(string='On Invoice')        

    @api.multi
    def action_open_window(self):
        context = self._context
        
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('move.analysis.form.inherit', 'form'))
        view_res2 = self._cr.fetchone()[0]        
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('move.analysis.tree', 'tree'))
        view_res = self._cr.fetchone()[0]
        
        if self.from_date:
            self = self.with_context(date_from = self.from_date)
        if self.to_date:
            self = self.with_context(date_to = self.to_date)
        domain=[]        
        if(self.default_code):    
            domain.append(('product_code','=ilike',self.default_code+'%'))             
        if(self.product_brand_id):    
            domain.append(('product_brand_id','=',self.product_brand_id.id))           
        if(self.state_id):    
            domain.append(('state_id','=',self.state_id.id))            
        if(self.partner_id):    
            domain.append(('partner_id','=',self.partner_id.id))            
        if(self.loc_rack):
            domain.append(('loc_rack','=', self.loc_rack))      
        if(self.categ_id): 
            categ_obj=self.env['product.category']
            categ_ids = categ_obj.search([('parent_id', 'child_of', [self.categ_id.id])], order="id")  
            domain.append(('categ_id','in',categ_ids.ids))                      
        if (self.product_id):
            domain.append(('product_id','=',self.product_id.id))            
        if(self.purchase): 
            domain.append(('picking_type_id.code','=','incoming')) 
        if(self.sale): 
            domain.append(('picking_type_id.code','=','outgoing'))     
        if(self.bl): 
            domain.append(('invoice_state','=','2binvoiced')) 
        if(self.bl_invoice): 
            domain.append(('invoice_id','!=','invoiced'))              
        if(self.from_date): 
            domain.append(('date','>=',self.from_date))               
        if(self.to_date): 
            domain.append(('date','<=',self.to_date))             
        return {
            'name': _('Move Status'),
            'context': context,
            'view_type': 'form',
            'view_mode': 'tree',
            'res_model':'stock.move',
            'type': 'ir.actions.act_window',
            'domain': domain,
            'views': [(view_res,'tree'), (view_res2,'form')],
            'view_id': False,
            'search_view_id': False,
        }

class report_productqtybycateg(models.TransientModel):
    _name = 'report.productqtybycateg'
    _description = 'Product By Category'
    
    categ_id=fields.Many2one('product.category', string='Product Category')
    classe=fields.Many2one('product.category', string='Product Classe', domain=[('classe','=','True')])
    
    @api.v7
    def check_report(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read(cr, uid, ids, ['categ_id','classe'], context=context)[0]
        used_context = self._build_contexts(cr, uid, ids, data, context=context)
        data['form']['used_context'] = dict(used_context, lang=context.get('lang', 'en_US'))
        return self._print_report(cr, uid, ids, data, context=context)
    
    @api.v7
    def _build_contexts(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        result = {}
        result['categ_id'] = 'categ_id' in data['form'] and data['form']['categ_id'] or False
        result['classe'] = 'classe' in data['form'] and data['form']['classe'] or False
        return result
    
    @api.v7
    def _print_report(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['categ_id','classe'])[0])
        return self.pool['report'].get_action(cr, uid, [], 'stock_reporting.report_productqtybycateg', data=data, context=context)

class stock_date_analysis(models.TransientModel):
    _name = 'stock.date.analysis'
    _description = 'Stock date analysis'


    date = fields.Date(string='Date', required=True, default=datetime.today())
    product_id = fields.Many2one('product.product', string='Product')
    categ_id = fields.Many2one('product.category', string='Product Category')
    loc_rack = fields.Char(string='Rack', size=16)



    @api.multi
    def action_open_window(self):
        context = self._context

        domain = []

        if (self.product_id):
            domain.append(('product_id', '=', self.product_id.id))

        if (self.categ_id):
            categ_obj = self.env['product.category']
            categ_ids = categ_obj.search([('parent_id', 'child_of', [self.categ_id.id])], order="id")
            domain.append(('categ_id', 'in', categ_ids.ids))


        if (self.loc_rack):
            domain.append(('loc_rack', '=', self.loc_rack))

        data = self.read(['date', 'product_id', 'categ_id','classe_categ_id','loc_rack'])[0]
        ctx = context.copy()
        ctx['data'] = data



        return {
            'name': _('Stock in a date'),
            'context': ctx,
            'view_type': 'form',
            'view_mode': 'tree',
            'res_model': 'stock.date',
            'type': 'ir.actions.act_window',
            'domain': domain,
            'Target': 'menu',
            'view_id': False,
            'search_view_id': False,
        }

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: