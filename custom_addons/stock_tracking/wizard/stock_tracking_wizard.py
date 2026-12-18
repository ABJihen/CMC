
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


class Wizard(models.TransientModel):
    """ To create purchase order for product"""

    _name = 'product.product.wizard'
    _description = "Product make purchase order"

    orders = fields.Many2one('purchase.order', string='purchase order',domain=[('state','=','draft')])


    @api.multi
    def makeOrder(self):
        purchase_obj = False
        products = self.env['product.product'].browse(self.env.context.get('active_ids'))
        pro= products[0]
        order = self.orders.id
        if order:
            for product in products:
                order_product = self.env['purchase.order.line'].search(
                    [('product_id', '=', product.id), ('state', '=', 'draft')], limit=1)
                order_product_id = order_product.id
                if not order_product_id:
                    purchase_line_obj = self.env['purchase.order.line'].create(
                        {
                            'product_id': product.id,
                            'name': product.name,
                            'date_planned': fields.datetime.now(),
                            'product_qty': 0.0,
                            'product_uom': product.uom_id.id,
                            'price_unit': 0.0,
                            'order_id': order,

                        })
                else:
                    raise Warning(_("the product : %s is commanded in purchase order n°: %s.") % (
                        product.name, order_product.order_id.name))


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

            for product in products:
                if product.reference_supplier:
                    order_product = self.env['purchase.order.line'].search(
                        [('product_id', '=', product.id), ('state', '=', 'draft')], limit=1)
                    order_product_id = order_product.id
                    if not order_product_id:
                        partner = product.reference_supplier
                        if pro.reference_supplier == partner:
                            payment_term_id = product.reference_supplier.property_payment_term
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
                                    'product_id': product.id,
                                    'name': product.name,
                                    'date_planned': fields.datetime.now(),
                                    'product_qty': 0.0,
                                    'product_uom': product.uom_id.id,
                                    'price_unit': 0.0,
                                    'order_id': purchase_obj.id,

                                })

                        else:
                            raise Warning(_("Alert \n"
                                            "non-identical partner"))
                    else:
                        raise Warning(_("the product : %s is commanded in purchase order n°: %s.") % (
                            product.name, order_product.order_id.name))
                    ir_model_data = self.env['ir.model.data']
                    try:
                        view_id = ir_model_data.get_object_reference('purchase', 'purchase_order_form')[1]
                    except ValueError:
                        view_id = False
                else:
                    raise Warning(_("No partner declared for product: [%s] %s") % (
                        product.default_code,product.name))
            return {
                'name': purchase_obj.name,
                'view_type': 'form',
                'view_mode': 'form',
                'views': [(view_id, 'form')],
                'res_model': 'purchase.order',
                'target': 'current',
                'res_id': purchase_obj.id,
                'view_id': view_id,
                'type': 'ir.actions.act_window'
            }


class product_sale_lower_wizard(models.TransientModel):
    _name = 'product.sale.lower.wizard'
    _description = 'Product Sale Lower Wizard'



    partner_id = fields.Many2one('res.partner', 'Partner' ,domain=[('customer','=','True')])
    product_id = fields.Many2one('product.product', 'Product' )
    categ_id = fields.Many2one('product.category', 'Product Category', )
    salesman_id= fields.Many2one('res.partner',string='Salesman',domain=[('salesman','=','True')])


    @api.multi
    def show_product_lower_sale(self):

        domain = []
        if self.partner_id:
            domain.append(('partner_id', '=', self.partner_id.id))

        if self.product_id:
            domain.append(('product_id', '=', self.product_id.id))

        if self.categ_id:
            categ_obj = self.env['product.category']
            categ_ids = categ_obj.search([('parent_id', 'child_of', [self.categ_id.id])], order="id")
            domain.append(('categ_id', 'in', categ_ids.ids))

        if self.salesman_id:
            domain.append(('salesman_id','=',self.salesman_id.id))

        return {
            'name': _('Product Sale Lower'),
            'view_type': 'form',
            "view_mode": 'tree',
            'res_model': 'product.sale.lower',
            'type': 'ir.actions.act_window',
            'domain': domain,
            'view_id': False,
            'search_view_id': False
        }

    @api.multi
    def show_product_non_sale(self):

        domain = []
        if (self.partner_id):
            domain.append(('partner_id', '=', self.partner_id.id))

        if (self.product_id):
            domain.append(('product_id', '=', self.product_id.id))

        if (self.categ_id):
            categ_obj = self.env['product.category']
            categ_ids = categ_obj.search([('parent_id', 'child_of', [self.categ_id.id])], order="id")
            domain.append(('categ_id', 'in', categ_ids.ids))
        if self.salesman_id:
            domain.append(('salesman_id','=',self.salesman_id.id))

        domain.append(('quarter_sale', '=', False))

        return {
            'name': _('Product Non sold'),
            'view_type': 'form',
            "view_mode": 'tree',
            'res_model': 'product.non.sold',
            'type': 'ir.actions.act_window',
            'domain': domain,
            'view_id': False,
            'search_view_id': False
        }
