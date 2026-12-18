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

import json

class sale_analysis(models.TransientModel):
    _name = 'sale.analysis'
    _description = 'Sale Analysis'
    
    default_code= fields.Char('Default Code', size=16)
    partner_id = fields.Many2one('res.partner', 'Partner', )

    product_id = fields.Many2one('product.product', 'Product', )
    categ_id = fields.Many2one('product.category', 'Product Category', )
    classe_categ_id = fields.Many2one('product.category', 'Product Classe',)
    product_brand_id = fields.Many2one('product.brand', 'Product Brand', )
    from_date = fields.Date('From')
    to_date = fields.Date('To')

        
    
    @api.v7
    def action_open_window(self, cr, uid, ids, context=None):
        """
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: the ID or list of IDs if we want more than one

            @return:
        """
        if context is None:
            context = {}
        data = self.read(cr, uid, ids, context=context)[0]
        ctx = context.copy()
        ctx['from_date'] = data['from_date']
        ctx['to_date'] = data['to_date']
      
        cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('sale.analysis.graph', 'graph'))
        view_res2 = cr.fetchone()[0]
        cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('sale.analysis.tree', 'tree'))
        view_res = cr.fetchone()[0]
        domain=[]
    
        product_ids=[]
        if(data['default_code']):    
            domain.append(('default_code','ilike',data['default_code']))
        
        
        if(data['partner_id']):    
            #partner_name=self.pool.get('res.partner').browse(cr,uid,data.partner_id.id).name
            # domain.append(('seller_ids','=',partner_name))           
            line_ids=self.pool.get('stock.move').search(cr,uid,[('picking_id.partner_id','=',data['partner_id'][0]),('picking_id.state','=',('done')),('picking_id.picking_type_id.code','=','incoming')])
            products=self.pool.get('stock.move').read(cr,uid,line_ids,['product_id'])

            for product in products:
                product_ids.append(product['product_id'][0])
            domain.append(('id','in',product_ids))

        if(data['product_id']):    
            domain.append(('id','=',data['product_id'][0]))        
        if(data['categ_id']): 
            categ_obj=self.pool.get('product.category') 
            categ_ids = categ_obj.search(cr, uid, [('parent_id',
                             'child_of', [data['categ_id'][0]])], order="id",
                             context=context)  
            domain.append(('categ_id','in',categ_ids))
        if(data['classe_categ_id']):    
            domain.append(('product_tmpl_id.classe','=',data['classe_categ_id'][0]))  
        if(data['product_brand_id']):    
            domain.append(('product_brand_id','=',data['product_brand_id'][0]))




 
            
            
        return {
            'name': _('Product Sale'),
            'context': ctx,
            'view_type': 'form',
            "view_mode": 'tree,graph',
            'res_model':'product.product',
            'type': 'ir.actions.act_window',     
            'domain': domain,
            'views': [(view_res,'tree'), (view_res2,'graph')],
            'view_id': False,
            'search_view_id':False
        }

class product_margin_analysis(models.TransientModel):
    _name = 'product.margin.analysis'
    _description = 'Product Margin Analysis'
    
    default_code = fields.Char('Default Code', size=16)
    partner_id = fields.Many2one('res.partner', 'Partner')
    product_id = fields.Many2one('product.product', 'Product')
    categ_id = fields.Many2one('product.category', 'Product Category')
    classe_categ_id = fields.Many2one('product.category', 'Product Classe')
    product_brand_id = fields.Many2one('product.brand', 'Product Brand')


    @api.multi
    def action_open_window(self):
        """
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: the ID or list of IDs if we want more than one

            @return:
        """       
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('product.margin.analysis.graph', 'graph'))
        view_res2 = self._cr.fetchone()[0]
        self._cr.execute('select id,name from ir_ui_view where name=%s and type=%s', ('product.margin.analysis.tree', 'tree'))
        view_res = self._cr.fetchone()[0]
        
        domain=[]
        
        if(self.default_code):    
            domain.append(('default_code','ilike',self.default_code))
        
        
        if(self.partner_id):    
            partner_name=self.env['res.partner'].browse(self.partner_id.id).name
            domain.append(('seller_ids','=',partner_name))            
        if(self.product_id):    
            domain.append(('id','=',self.product_id.id))        
        if(self.categ_id): 
            categ_obj=self.env['product.category'] 
            categ_ids = categ_obj.search([('parent_id','child_of', [self.categ_id.id])], order="id")  
            domain.append(('categ_id','in',categ_ids.ids))
        if(self.classe_categ_id):    
            domain.append(('product_tmpl_id.classe','=',self.classe_categ_id.id))  
        if(self.product_brand_id):    
            domain.append(('product_brand_id','=',self.product_brand_id.id))             
  
        return {
            'name': _('Product Margin'),
            'view_type': 'form',
            "view_mode": 'tree',
            'res_model':'product.product',
            'type': 'ir.actions.act_window',     
            'domain': domain,
            'views': [(view_res,'tree'),(view_res2,'graph')],
            'view_id': False,
            'search_view_id': False
        }


class order_customer_analysis(models.TransientModel):
    _name = 'order.customer.analysis'
    _description = 'Order Customer Analysis'
         
    from_date = fields.Datetime('From')
    to_date = fields.Datetime('To')      
    product_id = fields.Many2one('product.product', 'Product' )
    partner_id = fields.Many2one('res.partner', 'Partner' )
    supplier_id = fields.Many2one('res.partner', 'Supplier', )
    contact_id = fields.Many2one('res.users', 'Contact', )
    categ_id = fields.Many2one('product.category', 'Product Category')
    sale_not_sold = fields.Boolean('Sale not sold')
    cancel_instance = fields.Boolean('Cancel instance')
    bl_global = fields.Boolean('BL global')

    @api.multi
    def action_open_window(self):
        """
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param ids: the ID or list of IDs if we want more than one

            @return:
        """
        context = self._context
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

    @api.multi
    def xls_export(self):

        self.ensure_one()
        data = {}
        data['ids'] = self.env.context.get('active_ids', [])
        data['model'] = self.env.context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read()
        if self._context.get('xls_export') == 1:
            return {
                    'type': 'ir.actions.report.xml',
                    'report_name': 'sale_reporting.backorder_cumulated_xls',
                    'datas': data,
                }


class purchase_order_wizard(models.TransientModel):
    """ To create purchase order for product"""

    _name = 'purchase.order.wizard'
    _description = "instance make purchase order"

    orders = fields.Many2one('purchase.order', string='purchase order',domain=[('state','=','draft')])
    @api.multi
    def makeOrder(self):
        purchase_obj = False
        moves = self.env['stock.move'].browse(self.env.context.get('active_ids'))
        mov= moves[0]
        order = self.orders.id
        if order:
            for move in moves:

                order_move = self.env['purchase.order.line'].search(
                    [('product_id', '=', move.product_id.id), ('state', '=', 'draft')], limit=1)
                order_move_id = order_move.id
                if not order_move_id:
                    purchase_line_obj = self.env['purchase.order.line'].create(
                        {
                            'product_id': move.product_id.id,
                            'name': move.name,
                            'date_planned': fields.datetime.now(),
                            'product_qty': 0.0,
                            'product_uom': move.product_uom.id,
                            'price_unit': 0.0,
                            'order_id': order,

                        })
                else:
                    raise Warning(_("the product : %s is commanded in purchase order n°: %s.") % (
                        move.product_id.name, order_move.order_id.name))

            return {
                'name': _('Create purchase order'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'purchase.order',
                'target': 'current',
                'res_id': order,
                'view_id': False,
                'type': 'ir.actions.act_window'
            }
        else:
            for move in moves:
                if move.supplier_id:
                    order_move =self.env['purchase.order.line'].search([('product_id', '=',move.product_id.id),('state','=','draft')],limit=1)
                    order_move_id = order_move.id
                    if not order_move_id:
                        partner = move.supplier_id
                        payment_term_id = move.supplier_id.property_payment_term
                        picking_type_id = self.env['purchase.order']._get_picking_in()
                        location_id = False
                        if picking_type_id:
                            picktype = self.env["stock.picking.type"].browse(picking_type_id)
                            if picktype.default_location_dest_id:
                                location_id = picktype.default_location_dest_id.id
                        if not purchase_obj:
                            purchase_obj = self.env['purchase.order'].create(
                                {
                                    'partner_id': partner.id,
                                    'partner_ref': '',
                                    'date_order': fields.datetime.now(),
                                    'invoice_method': 'manual',
                                    'picking_type_id': picking_type_id,
                                    'minimum_planned_date': False,
                                    'location_id': location_id,
                                    'payment_term_id': payment_term_id.id,
                                    'currency_id': partner.property_product_pricelist_purchase.currency_id.id,
                                    'pricelist_id': partner.property_product_pricelist_purchase.id,

                                })
                        purchase_line_obj = self.env['purchase.order.line'].create(
                            {
                                'product_id': move.product_id.id,
                                'name': move.name,
                                'date_planned': fields.datetime.now(),
                                'product_qty': 0.0,
                                'product_uom': move.product_uom.id,
                                'price_unit': 0.0,
                                'order_id': purchase_obj.id,

                            })
                    else:
                        raise Warning(_("the product : %s is commanded in purchase order n°: %s.")%(move.product_id.name,order_move.order_id.name))
                else:
                    raise Warning(_("No partner declared for picking: %s ") % (
                        move.picking_id.name))

            return {
                'name': _('Create purchase order'),
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'purchase.order',
                'target': 'current',
                'res_id': purchase_obj.id,
                'view_id': False,
                'type': 'ir.actions.act_window'
            }

class stock_picking_wizard(models.TransientModel):
    """ To create delivery order for product"""

    _name = 'stock.picking.wizard'
    _description = "instance make purchase order"

    #delivery_order = fields.Many2one('stock.picking', string='delivery order',domain=[('picking_type_code',' = ','outgoing'),('state','=','confirmed')])

    @api.multi
    def makeOrder(self):
        sale_obj= False
        sale_office_obj= False
        moves = self.env['stock.move'].browse(self.env.context.get('active_ids'))
        mov = moves[0]
        partner=mov.partner.id
        client_order_ref = ("Commande crée à partir des instances")
        product_number = len(moves)

        sale_office_obj = self.env['sale.office.order'].create(
            {
                'order_date' : datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                'partner_id' : partner,
                'product_number': product_number,

            })

        sale_obj = self.env['sale.order'].create(
            {
                'partner_id': partner,
                'client_order_ref':client_order_ref,
                'office_order_number': sale_office_obj.id,

            })

        for move in moves:
            if move.partner.id == partner:
                move.write({'state': "cancel"})

                stock_move_obj = self.env['sale.order.line'].create(
                    {
                        'product_id': move.product_id.id,
                        'name': move.name,
                        'product_uom_qty': move.product_uom_qty,
                        'product_uom': move.product_uom.id,
                        'price_unit': move.price,
                        'order_id': sale_obj.id,

                    })
            else:
                raise Warning(_("Partner not identical : %s ") % (
                    move.picking_id.name))
        sale_obj.action_button_autoriser()
        sale_obj.action_view_delivery()
        moves.write({'ref_bl_global': sale_obj.name})


        return {
            'name': _('Create Global BL '),
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'stock.picking',
            'target': 'current',
            'res_id': sale_obj.picking_ids.id,
            'view_id': False,
            'type': 'ir.actions.act_window'
        }