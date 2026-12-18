# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (c) 2010-2013 Elico Corp. All Rights Reserved.
#    Author: Andy Lu <andy.lu@elico-corp.com>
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

from openerp import models, fields, osv, api, _
import openerp.addons.decimal_precision as dp
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp.tools import float_compare, float_is_zero

from openerp import netsvc
from openerp.tools import float_compare,float_round
from openerp import SUPERUSER_ID
import time
import os

class stock_move_add(models.TransientModel):
    _name = "stock.move.add"
    _description = "Add new Move for Production Order"

    @api.model
    def _default_location_destination(self):
        """ Gets default address of partner for destination location
        @return: Address id or False
        """
        if not self._context.get('mo_id', False) or not self._context.get('active_id', False) :
            mod_obj = self.env['ir.model.data']
            location_model, location_id = mod_obj.get_object_reference('stock', 'stock_location_production')
        else:
            mrp_obj = self.env['mrp.production']
            production = mrp_obj.browse(self._context.get('mo_id', False) or self._context.get('active_id', False))
            location_id = production.product_id.property_stock_production.id
        return location_id

    @api.model    
    def _default_location_source(self):
        """ Gets default address of partner for source location
        @return: Address id or False
        """
        return self._context.get('location_id', False)    
    
    date_expected = fields.Datetime('Scheduled Date', required=True, default=lambda *a: time.strftime('%Y-%m-%d %H:%M:%S'))
    product_id = fields.Many2one('product.product', 'Product', required=True, domain=[('type','<>','service')])
    product_qty = fields.Float('Quantity', digits=dp.get_precision('Product Unit of Measure'), required=True, default=1.0)
    product_uom = fields.Many2one('product.uom', 'Unit of Measure', required=True )
    product_uos_qty = fields.Float('Quantity (UOS)', digits=dp.get_precision('Product Unit of Measure'))
    product_uos = fields.Many2one('product.uom', 'Product UOS')
    location_id = fields.Many2one('stock.location', 'Source Location', required=True, default=_default_location_source)
    location_dest_id = fields.Many2one('stock.location', 'Destination Location', required=True, default=_default_location_destination)
    prodlot_id = fields.Many2one('stock.production.lot', 'Serial Number')

    @api.multi
    def onchange_lot_id(self, prodlot_id=False, product_qty=False, loc_id=False, product_id=False, uom_id=False, context=None):
        """ On change of production lot gives a warning message.
        @param prodlot_id: Changed production lot id
        @param product_qty: Quantity of product
        @param loc_id: Location id
        @param product_id: Product id
        @return: Warning message
        """
        if not prodlot_id or not loc_id:
            return {}
            
            
        ctx = context and context.copy() or {}
        ctx['location_id'] = loc_id
        ctx.update({'raise-exception': True})
        
        
        uom_obj = self.env['product.uom']
        product_obj = self.env['product.product']
        product_uom = product_obj.browse(product_id).uom_id
        prodlot = self.env['stock.production.lot'].browse(prodlot_id)
        location = self.env['stock.location'].browse(loc_id)
        uom = uom_obj.browse(uom_id)
        amount_actual = uom_obj._compute_qty_obj(product_uom, prodlot.stock_available, uom)
        warning = {}
        if (location.usage == 'internal') and (product_qty > (amount_actual or 0.0)):
            warning = {
                'title': _('Insufficient Stock for Serial Number !'),
                'message': _('You are moving %.2f %s but only %.2f %s available for this serial number.') % (product_qty, uom.name, amount_actual, uom.name)
            }
        return {'warning': warning}

    @api.multi    
    def onchange_quantity(self, product_id, product_qty, product_uom, product_uos):
        """ On change of product quantity finds UoM and UoS quantities
        @param product_id: Product id
        @param product_qty: Changed Quantity of product
        @param product_uom: Unit of measure of product
        @param product_uos: Unit of sale of product
        @return: Dictionary of values
        """
        result = {
                  'product_uos_qty': 0.00
          }
        warning = {}

        if (not product_id) or (product_qty <=0.0):
            result['product_qty'] = 0.0
            return {'value': result}

        product_obj = self.env['product.product']
        uos_coeff = product_obj.browse(product_id).read(['uos_coeff'])
        
        # Warn if the quantity was decreased 
        if self.ids:
            for move in self.read(['product_qty']):
                if product_qty < move['product_qty']:
                    warning.update({
                       'title': _('Information'),
                       'message': _("By changing this quantity here, you accept the "
                                "new quantity as complete: OpenERP will not "
                                "automatically generate a back order.") })
                break

        if product_uos and product_uom and (product_uom != product_uos):
            result['product_uos_qty'] = product_qty * uos_coeff['uos_coeff']
        else:
            result['product_uos_qty'] = product_qty

        return {'value': result, 'warning': warning}

    @api.multi    
    def onchange_uos_quantity(self, product_id, product_uos_qty, product_uos, product_uom):
        """ On change of product quantity finds UoM and UoS quantities
        @param product_id: Product id
        @param product_uos_qty: Changed UoS Quantity of product
        @param product_uom: Unit of measure of product
        @param product_uos: Unit of sale of product
        @return: Dictionary of values
        """
        result = {
                  'product_qty': 0.00
          }
        warning = {}

        if (not product_id) or (product_uos_qty <=0.0):
            result['product_uos_qty'] = 0.0
            return {'value': result}

        product_obj = self.env['product.product']
        uos_coeff = product_obj.browse(product_id).read(['uos_coeff'])
        
        # Warn if the quantity was decreased 
        for move in self.read(['product_uos_qty']):
            if product_uos_qty < move['product_uos_qty']:
                warning.update({
                   'title': _('Warning: No Back Order'),
                   'message': _("By changing the quantity here, you accept the "
                                "new quantity as complete: OpenERP will not "
                                "automatically generate a Back Order.") })
                break

        if product_uos and product_uom and (product_uom != product_uos):
            result['product_qty'] = product_uos_qty / uos_coeff['uos_coeff']
        else:
            result['product_qty'] = product_uos_qty
        return {'value': result, 'warning': warning}
   
    @api.multi 
    def onchange_product_id(self, prod_id=False):
        """ On change of product id, if finds UoM, UoS, quantity and UoS quantity.
        @param prod_id: Changed Product id
        @return: Dictionary of values
        """
        if not prod_id:
            return {}
        
        product = self.env['product.product'].browse([prod_id])[0]
        uos_id  = product.uos_id and product.uos_id.id or False
        result = {
            'product_uom': product.uom_id.id,
            'product_uos': uos_id,
            'product_qty': 1.00,
            'product_uos_qty' : self.env['stock.move'].onchange_quantity(prod_id, 1.00, product.uom_id.id, uos_id)['value']['product_uos_qty'],
            'prodlot_id' : False,
        }
        return {'value': result}

    @api.multi     
    def _get_raw_material_procure_method(self, product, location_id=False, location_dest_id=False):
        '''This method returns the procure_method to use when creating the stock move for the production raw materials
        Besides the standard configuration of looking if the product or product category has the MTO route,
        you can also define a rule e.g. from Stock to Production (which might be used in the future like the sale orders)
        '''
        warehouse_obj = self.env['stock.warehouse']
        routes = product.route_ids + product.categ_id.total_route_ids

        if location_id and location_dest_id:
            pull_obj = self.env['procurement.rule']
            pulls = pull_obj.search([('route_id', 'in', [x.id for x in routes]),
                                            ('location_id', '=', location_dest_id),
                                            ('location_src_id', '=', location_id)])
            if pulls:
                return pull_obj.browse(pulls[0]).procure_method

        try:
            mto_route = warehouse_obj._get_mto_route()
        except:
            return "make_to_stock"

        if mto_route in [x.id for x in routes]:
            return "make_to_order"
        return "make_to_stock"
        
    @api.multi     
    def _create_previous_move(self, move_id, product, source_location_id, dest_location_id):
        '''
        When the routing gives a different location than the raw material location of the production order, 
        we should create an extra move from the raw material location to the location of the routing, which 
        precedes the consumption line (chained).  The picking type depends on the warehouse in which this happens
        and the type of locations. 
        '''
        loc_obj = self.env['stock.location']
        stock_move = self.env['stock.move']
        type_obj = self.env['stock.picking.type']
        # Need to search for a picking type
        move = stock_move.browse(move_id)
        src_loc = loc_obj.browse(source_location_id)
        dest_loc = loc_obj.browse(dest_location_id)
        code = stock_move.browse(move).get_code_from_locs(src_loc, dest_loc)
        if code == 'outgoing':
            check_loc = src_loc
        else:
            check_loc = dest_loc
        wh = loc_obj.get_warehouse(check_loc)
        domain = [('code', '=', code)]
        if wh: 
            domain += [('warehouse_id', '=', wh)]
        types = type_obj.search(domain)
        move = stock_move.browse(move_id).copy(default = {
            'location_id': source_location_id,
            'location_dest_id': dest_location_id,
            'procure_method': self._get_raw_material_procure_method(product, location_id=source_location_id,
                                                                    location_dest_id=dest_location_id),
            'raw_material_production_id': False, 
            'move_dest_id': move_id,
            'picking_type_id': types and types[0] or False,
        })
        return move_created_ids

    @api.multi    
    def add_production_consume_line(self, new_move, production):
        stock_move = self.env['stock.move']
        loc_obj = self.env['stock.location']
        # Internal shipment is created for Stockable and Consumer Products
        if new_move.product_id.type not in ('product', 'consu'):
            return False
        destination_location_id = new_move.location_dest_id.id or production.product_id.property_stock_production.id
        source_location_id = new_move.location_id.id or production.location_src_id.id
        prod_location_id = source_location_id
        prev_move= False
        if production.bom_id.routing_id and production.bom_id.routing_id.location_id and production.bom_id.routing_id.location_id.id != source_location_id:
            prev_move = True
        product=new_move.product_id    
        move_id = stock_move.create({
            'name': production.name,
            'date': new_move.date_expected,
            'product_id': new_move.product_id.id,
            'product_uom_qty': new_move.product_qty,
            'product_uom': new_move.product_uom.id,
            'product_uos_qty': new_move.product_uos and new_move.product_uos_qty or False,
            'product_uos': new_move.product_uos and new_move.product_uos.id or False,
            'location_id': source_location_id,
            'location_dest_id': destination_location_id,
            'company_id': production.company_id.id,
            'state': 'confirmed',
            'procure_method': prev_move and 'make_to_stock' or self._get_raw_material_procure_method(product, location_id=source_location_id,
                                                                                                     location_dest_id=destination_location_id), #Make_to_stock avoids creating procurement
            'raw_material_production_id': production.id,
            #this saves us a browse in create()
            'price_unit': new_move.product_id.standard_price,
            'origin': production.name,
            'warehouse_id': loc_obj.get_warehouse(production.location_src_id),
            'group_id': production.move_prod_id.group_id.id,
        })
        if prev_move:
            prev_move = self._create_previous_move(move_id, new_move.product_id, prod_location_id, source_location_id)
            stock_move.action_confirm([prev_move])
        return move_id
        
    
    @api.multi   
    def add_mo_product(self):
        """ Add new move.
        @return: True.
        """        
        if not self._context.get('mo_id', False) or not self._context.get('active_id', False) :
            raise osv.except_osv(_('Exception!'), _('Can not create the Move related to MO'))
        
        mrp_obj = self.env['mrp.production']
        production = mrp_obj.browse(self._context.get('mo_id', False) or self._context.get('active_id', False))

        prod_line_obj = self.env['mrp.production.product.line']
        line_ids = prod_line_obj.search([('production_id','=', production.id),('product_id','=', self.product_id.id)])
        if line_ids:
            pl = prod_line_obj.browse(line_ids[0]) 
            qty_in_line_uos = False           
            product_uom_obj = self.env['product.uom']
            qty_in_line_uom = product_uom_obj._compute_qty(pl.product_uom.id, self.product_qty, to_uom_id=self.product_uom.id)
            vals={'product_qty': pl.product_qty + qty_in_line_uom}
            if pl.product_uos and self.product_uos and pl.product_uos_qty and self.product_uos_qty:
                qty_in_line_uos = product_uom_obj._compute_qty(pl.product_uos.id, self.product_uos_qty or 0.0, to_uom_id=self.product_uos.id)
                vals={'product_uos_qty': pl.product_uos_qty or 0.0 + qty_in_line_uos}
            prod_line_obj.write([pl.id], vals)
            
            found = False
            for move in production.move_lines:
                if move.product_id.id == self.product_id.id:
                    vals={'product_qty': move.product_qty + qty_in_line_uom}
                    if qty_in_line_uos:
                        vals={'product_uos_qty': move.product_uos_qty or 0.0 + qty_in_line_uos}
                    self.env['stock.move'].browse([move.id]).write(vals)
                    found = True
                    break
            consume_move_id = False
            if not found:
                consume_move_id = self.add_production_consume_line(self, production)
        else:
            line = {
                'name': self.product_id.name,
                'product_id': self.product_id.id,
                'product_qty': self.product_qty,
                'product_uom': self.product_uom.id,
                'product_uos_qty': self.product_uos and self.product_uos_qty or False,
                'product_uos': self.product_uos and self.product_uos.id or False,
                'production_id': production.id,
            }
            prod_line_obj.create(line)
            consume_move_id = self.add_production_consume_line(self, production)
        #shipment_id = self._make_production_internal_shipment(cr, uid, production, context=context)
        
        #shipment_move_id = self.add_production_internal_shipment_line(self, production, consume_move_id)
        #procurement_id = self.add_production_line_procurement(self, production, shipment_move_id)
        #self.env['procurement.order'].write([procurement_id], {'close_move':  True})
        
        return True

class stock_move(models.Model):
    _inherit = "stock.move"
    
    cal_cost = fields.Boolean('Calculated Cost', default=False)

    #
    # Cancel move => cancel others move and pickings
    #
    @api.multi   
    def action_consume_cancel(self):
        """ Cancels the moves and if all moves are cancelled it cancels the picking.
        @return: True
        """
        if not self.ids:
            return True

        sm_ids = self.search([('move_dest_id','=', self.id)])
        sp_picking = False
        if sm_ids:
            for move in self.browse(sm_ids):
                sp_picking = move.picking_id
                if move.state == 'done':
                    self.browse([move.id]).write({'state': 'cancel'})
                else:
                    self.browse([move.id]).action_cancel()
        if sp_picking:            
            mrp_obj = self.env['mrp.production']
            mo_ids = mrp_obj.search([('picking_id','=', sp_picking.id)])
            if mo_ids:
                prod_line_obj = self.env['mrp.production.product.line']
                ml_ids = prod_line_obj.search([('production_id','=', mo_ids[0]),('product_id','=', self.product_id.id)])
                if ml_ids:
                    prod_line = prod_line_obj.browse(ml_ids)[0]
                    compare = float_compare(prod_line.product_qty, self.product_qty, precision_rounding=4)
                    if compare == 0:
                        prod_line_obj.unlink([prod_line.id])
                    elif compare > 0:
                        prod_line_obj.browse([prod_line.id]).write({'product_qty': prod_line.product_qty - self.product_qty})
                    
        self.browse([self.id]).action_cancel()

class mrp_production(models.Model):
    """
    Production Orders / Manufacturing Orders
    """
    _inherit = 'mrp.production'

    move_lines2 = fields.One2many('stock.move', 'raw_material_production_id', 'Consumed Products', domain=[('state', 'in', ('done', 'cancel'))], readonly=True)

    #old.api
    def action_produce(self, cr, uid, production_id, production_qty, production_mode, wiz=False, context=None):
        """ To produce final product based on production mode (consume/consume&produce).
        If Production mode is consume, all stock move lines of raw materials will be done/consumed.
        If Production mode is consume & produce, all stock move lines of raw materials will be done/consumed
        and stock move lines of final product will be also done/produced.
        @param production_id: the ID of mrp.production object
        @param production_qty: specify qty to produce in the uom of the production order
        @param production_mode: specify production mode (consume/consume&produce).
        @param wiz: the mrp produce product wizard, which will tell the amount of consumed products needed
        @return: True
        """
        stock_mov_obj = self.pool.get('stock.move')
        uom_obj = self.pool.get("product.uom")
        production = self.browse(cr, uid, production_id, context=context)
        production_qty_uom = uom_obj._compute_qty(cr, uid, production.product_uom.id, production_qty, production.product_id.uom_id.id)
        precision = self.pool['decimal.precision'].precision_get(cr, uid, 'Product Unit of Measure')

        main_production_move = False
        if production_mode == 'consume_produce':
            # To produce remaining qty of final product
            produced_products = {}
            for produced_product in production.move_created_ids2:
                if produced_product.scrapped:
                    continue
                if not produced_products.get(produced_product.product_id.id, False):
                    produced_products[produced_product.product_id.id] = 0
                produced_products[produced_product.product_id.id] += produced_product.product_qty
            for produce_product in production.move_created_ids:
                subproduct_factor = self._get_subproduct_factor(cr, uid, production.id, produce_product.id, context=context)
                lot_id = False
                if wiz:
                    lot_id = wiz.lot_id.id
                qty = min(subproduct_factor * production_qty_uom, produce_product.product_qty) #Needed when producing more than maximum quantity
                new_moves = stock_mov_obj.action_consume(cr, uid, [produce_product.id], qty,
                                                         location_id=produce_product.location_id.id, restrict_lot_id=lot_id, context=context)
                stock_mov_obj.write(cr, uid, new_moves, {'production_id': production_id}, context=context)
                remaining_qty = subproduct_factor * production_qty_uom - qty
                if not float_is_zero(remaining_qty, precision_digits=precision):
                    # In case you need to make more than planned
                    #consumed more in wizard than previously planned
                    extra_move_id = stock_mov_obj.copy(cr, uid, produce_product.id, default={'product_uom_qty': remaining_qty,
                                                                                             'production_id': production_id}, context=context)
                    stock_mov_obj.action_confirm(cr, uid, [extra_move_id], context=context)
                    stock_mov_obj.action_done(cr, uid, [extra_move_id], context=context)

                if produce_product.product_id.id == production.product_id.id:
                    main_production_move = produce_product.id

        if production_mode in ['consume', 'consume_produce']:
            if wiz:
                consume_lines = []
                for cons in wiz.consume_lines:
                    consume_lines.append({'product_id': cons.product_id.id, 'lot_id': cons.lot_id.id, 'product_qty': cons.product_qty})
            else:
                consume_lines = self._calculate_qty(cr, uid, production, production_qty_uom, context=context)
            for consume in consume_lines:
                remaining_qty = consume['product_qty']
                for raw_material_line in production.move_lines:
                    if raw_material_line.state in ('done', 'cancel'):
                        continue
                    if remaining_qty <= 0:
                        break
                    if consume['product_id'] != raw_material_line.product_id.id:
                        continue
                    consumed_qty = min(remaining_qty, raw_material_line.product_qty)
                    stock_mov_obj.action_consume(cr, uid, [raw_material_line.id], consumed_qty, raw_material_line.location_id.id,
                                                 restrict_lot_id=consume['lot_id'], consumed_for=main_production_move, context=context)
                    remaining_qty -= consumed_qty
                if not float_is_zero(remaining_qty, precision_digits=precision):
                    #consumed more in wizard than previously planned
                    product = self.pool.get('product.product').browse(cr, uid, consume['product_id'], context=context)
                    extra_move_id = self._make_consume_line_from_data(cr, uid, production, product, product.uom_id.id, remaining_qty, False, 0, context=context)
                    stock_mov_obj.write(cr, uid, [extra_move_id], {'restrict_lot_id': consume['lot_id'],
                                                                    'consumed_for': main_production_move}, context=context)
                    stock_mov_obj.action_done(cr, uid, [extra_move_id], context=context)

        self.message_post(cr, uid, production_id, body=_("%s produced") % self._description, context=context)

        # Remove remaining products to consume if no more products to produce
        if not production.move_created_ids and production.move_lines:
            stock_mov_obj.action_cancel(cr, uid, [x.id for x in production.move_lines], context=context)

        self.signal_workflow(cr, uid, [production_id], 'button_produce_done')
        
        if production_mode == 'consume':
            return True

        product_obj = self.pool.get('product.product')
        plan_obj = self.pool.get('procurement.order')
        if production.product_id.cost_method == 'standard':
            return True

        sm_ids = stock_mov_obj.search(cr, uid, [('name','=', production.name), ('state', '!=', 'done'), ('move_dest_id', '!=', False)], context=context)
        if sm_ids:                
            plan_ids = plan_obj.search(cr, uid, [('move_id','in', sm_ids)], context=context)
            plan_obj.action_done(cr, uid, plan_ids)

        cost_price = 0.0
        for move in production.move_lines2:
            if move.scrapped or move.state == 'cancel' or move.cal_cost:
                continue
            vals = {'cal_cost': True}
            if not move.price_unit:
                if move.product_uom.id == move.product_id.uom_id.id:
                    price_unit = move.product_id.standard_price
                else:                        
                    default_uom = move.product_id.uom_id.id
                    price_unit = uom_obj._compute_price(cr, uid, default_uom, move.product_qty, move.product_uom.id)
                vals['price_unit'] = price_unit
            else:
                price_unit = move.price_unit
            stock_mov_obj.write(cr, uid, [move.id], vals, context=context)
            cost_price += (move.product_qty * price_unit)
        
        qty_available = production.product_id.qty_available
        total_prod = 0.0
        for prod_id in production.move_created_ids2:
            if prod_id.product_uom.id == prod_id.product_id.uom_id.id:
                total_prod += prod_id.product_qty
            else:                        
                total_prod += prod_id.product_qty * prod_id.product_id.product_uom.factor * prod_id.product_uom.factor
        
        compare = float_compare(qty_available, 0.0, precision_rounding=4)
        if compare == 0:
            price_unit = cost_price / production_qty
        else:
            price_unit = ((qty_available - production_qty) * production.product_id.standard_price + cost_price ) / (qty_available)
        #price_unit = ( qty_available * production.product_id.standard_price + cost_price) / (qty_available + production_qty)
        digits = self.pool.get('decimal.precision').precision_get(cr, SUPERUSER_ID, 'Product Price')
        price_unit = float_round(price_unit, precision_digits=digits)
        move_ids = [ move.id for move in production.move_created_ids2 if not move.price_unit]
        stock_mov_obj.write(cr, uid, move_ids, {'price_unit':  price_unit}, context=context)
        #product_obj.write(cr, uid, [production.product_id.id], {'standard_price': price_unit}, context=context)

        return True

class move_scrap_directly(models.TransientModel):
    _name = "move.scrap.directly"
    _description = "Scrap Products"
    #_inherit = "stock.move.consume"

    product_id = fields.Many2one('product.product', 'Product', required=True, select=True)
    product_qty = fields.Float('Quantity', digits=dp.get_precision('Product Unit of Measure'), required=True)
    product_uom = fields.Many2one('product.uom', 'Product Unit of Measure', required=True)
    location_id = fields.Many2one('stock.location', 'Location', required=True, default=lambda *x: False)
    
    @api.multi
    def default_get(self, fields):
        """ Get default values
        @param self: The object pointer.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param fields: List of fields for default value
        @param context: A standard dictionary
        @return: default values of fields
        """
        res = super(move_scrap_directly, self).default_get(fields)
        move = self.env['stock.move'].browse(self._context['active_id'])
        location_obj = self.env['stock.location']
        scrpaed_location_ids = location_obj.search([('scrap_location','=',True)])

        if 'product_id' in fields:
            res.update({'product_id': move.product_id.id})
        if 'product_uom' in fields:
            res.update({'product_uom': move.product_uom.id})
        if 'product_qty' in fields:
            res.update({'product_qty': move.product_qty})
        if 'location_id' in fields:
            if scrpaed_location_ids:
                res.update({'location_id': scrpaed_location_ids[0]})
            else:
                res.update({'location_id': False})

        return res
        
    @api.multi
    def move_scrap_dir(self):
        """ To move scrapped products
        @param self: The object pointer.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: the ID or list of IDs if we want more than one
        @param context: A standard dictionary
        @return:
        """
        move_obj = self.env['stock.move']
        move_ids = self._context['active_ids']
        for data in self.browse():
            move_obj.browse(move_ids).write({'location_dest_id': data.location_id.id})
            move_obj.action_done(move_ids)
        return {'type': 'ir.actions.act_window_close'}

class return_scrap_directly(models.TransientModel):
    _name = "return.scrap.directly"
    _description = "Scrap Return Products"

    location_id = fields.Many2one('stock.location', 'Location', required=True, default=lambda *x: False)
    return_comment = fields.Text('From Return Location Moves')
    not_comment = fields.Text('Not From Return Locations')

    @api.multi
    def default_get(self, fields):
        """ Get default values
        @param self: The object pointer.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param fields: List of fields for default value
        @param context: A standard dictionary
        @return: default values of fields
        """
        res = super(return_scrap_directly, self).default_get(fields)
        moves = self.env['stock.move'].browse(self._context['active_ids'])
        location_obj = self.env['stock.location']
        scrpaed_location_ids = location_obj.search([('scrap_location','=',True)])

        if 'location_id' in fields:
            if scrpaed_location_ids:
                res.update({'location_id': scrpaed_location_ids[0]})
            else:
                res.update({'location_id': False})

        return_move = _('Exclude the done or cancel Moves:')
        not_return_move = _('Exclude the done or cancel Moves:')
        for move in moves:
            if move.state in ('done','cancel'):
                continue
            if move.location_id.location_return:
                return_move = os.linesep.join([return_move, '-'.join([move.name, move.product_id.name or '', move.location_id.name, move.location_dest_id.name])])
            else:
                not_return_move = os.linesep.join([not_return_move, '-'.join([move.name, move.product_id.name or '', move.location_id.name, move.location_dest_id.name])])

        if 'return_comment' in fields:
            res.update({'return_comment': return_move})
        if 'not_comment' in fields: 
            res.update({'not_comment': not_return_move})

        return res
        
    @api.multi 
    def move_scrap_dir(self):
        """ To move scrapped products
        @param self: The object pointer.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: the ID or list of IDs if we want more than one
        @param context: A standard dictionary
        @return:
        """
        move_obj = self.env['stock.move']
        move_ids = []
        for move in move_obj.browse(self._context['active_ids']):
            if move.state not in ('done','cancel') and move.location_id.location_return:
                move_ids.append(move.id)
        if move_ids:
            for data in self.browse():
                move_obj.browse(move_ids).write({'location_dest_id': data.location_id.id})
                move_obj.action_done(move_ids)
        return {'type': 'ir.actions.act_window_close'}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: