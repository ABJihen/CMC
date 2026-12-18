# -*- coding: utf-8 -*-
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
from openerp.tools.float_utils import float_compare
import logging
from openerp.osv import  osv,orm
from openerp.exceptions import except_orm, Warning, RedirectWarning
from datetime import datetime

_logger = logging.getLogger(__name__)

class purchase_order(models.Model):
    _inherit = "purchase.order"
    _name = "purchase.order"

    @api.one
    #@api.depends('picking_ids.state')
    def _get_picking_done(self):
        self.exit_picking_done = False
        for picking in self.picking_ids:
            if picking.state == 'done' :
                self.exit_picking_done = True

    @api.one
    def _compute_nbr_order_year(self):
        st = self.env['res.partner'].search([('id', '=', self.partner_id.id)])
        self.nbr_order_year = st.nbr_orders_year



    date_notice_reception = fields.Date('Date notice reception')
    date_notice_clearance = fields.Date('Note notice clearance')
    object_ids = fields.Many2many('purchase.object', 'purchase_order_object_rel', 'order_id', 'object_id', 'Object')
    date_transfer_file_transit_service = fields.Date('Date transfer of the file to the transit service')
    exit_picking_done = fields.Boolean(compute='_get_picking_done', string='partiel', store=True)
    closed_partial = fields.Boolean(string='Closed partial', strore=True, readonly=True)


    def wkf_confirm_order(self, cr, uid, ids, context=None):
        todo = []
        parameter_obj = self.pool.get('ir.config_parameter')
        param_test_blocage_purchase = parameter_obj.get_param(cr, uid, 'test.blocage.purchase')
        for po in self.browse(cr, uid, ids, context=context):
            if not any(line.state != 'cancel' for line in po.order_line):
                raise osv.except_osv(_('Error!'),
                                     _('You cannot confirm a purchase order without any purchase order line.'))
            if po.invoice_method == 'picking' and not any(
                    [l.product_id and l.product_id.type in ('product', 'consu') and l.state != 'cancel' for l in
                     po.order_line]):
                raise osv.except_osv(
                    _('Error!'),
                    _(
                        "You cannot confirm a purchase order with Invoice Control Method 'Based on incoming shipments' that doesn't contain any stockable item."))
            message=''
            for line in po.order_line.sorted(key=lambda r: r.create_date):
                if line.state=='draft':
                    todo.append(line.id)
                if param_test_blocage_purchase =='True':
                    if not po.partner_id.disable_bloc_purchase:
                        if line.product_id.type !='service':
                            confirmed_client_instance = 0
                            domain=[('picking_id.backorder_id', '!=', False),('state','!=','cancel'),('picking_id.state', 'not in', ('cancel', 'done')),
                                    ('picking_id.picking_type_code','=','outgoing'),('product_id','=',line.product_id.id)]

                            domain2 = [('picking_id.backorder_id', '=', False), ('picking_id.picking_type_code', '=', 'outgoing'),
                                      ('picking_id.state', 'not in', ('cancel', 'done')), ('state', 'not in', ('cancel', 'done')),
                                      ('product_id','=',line.product_id.id)]
                            stock_moves_ids = self.pool.get('stock.move').search(cr, uid,domain)
                            stock_moves_ids2 = self.pool.get('stock.move').search(cr, uid, domain2)
                            stock_moves_ids = stock_moves_ids +stock_moves_ids2
                            if stock_moves_ids:
                                for move in self.pool.get('stock.move').browse(cr, uid,stock_moves_ids):
                                    if move.instance_processing_state == 'Confirmé' or move.instance_processing_state == 'confirmed':
                                        confirmed_client_instance += move.product_qty



                            if line.product_id.nbr_month_rotation_stock > (3 * po.partner_id.nbr_orders_year):
                                message = message + (("* Article %s: Blocage de confirmation a cause de: Nombre de mois en rotation de stock (%s) > 3 * Nombre de commande par an (%s)! \n \n"
                                                ) % (line.product_id.default_code, line.product_id.nbr_month_rotation_stock, po.partner_id.nbr_orders_year))
                            if (line.product_qty - confirmed_client_instance + line.product_id.confirmed_supplier_order - line.product_id.qty_available) > (3 * line.product_id.stock_min_qty):
                                message = message + (("* Article %s: Blocage de confirmation a cause de: (Quantité commandé (%s) - Instance client confirmé(%s) + commande fournisseur confirmé(%s) - Quantité en stock(%s) > 3 * Stock minimum en quantité(%s)! \n \n"
                                                ) % (line.product_id.default_code, line.product_qty ,confirmed_client_instance,line.product_id.confirmed_supplier_order,
                                                     line.product_id.qty_available, line.product_id.stock_min_qty))

            if message != '':
                raise Warning(_("Alerte \n"+ message))
        self.pool.get('purchase.order.line').action_confirm(cr, uid, todo, context)
        for id in ids:
            self.write(cr, uid, [id], {'state': 'confirmed', 'validator': uid}, context=context)

        return True

    # old.api
    def correct_purchase(self, cr, uid, context=None):
        ids = self.pool.get('purchase.order').search(cr, uid, [('state', 'not in', ('draft', 'cancel', 'done'))],context)
        a=[]
        for po in self.browse(cr, uid, ids, context=context):
            if po.invoiced == False:
                print (po.name)
                is_invoiced = []
                if po.invoice_method == 'picking':
                    # We determine the invoiced state of the PO line based on the invoiced state
                    # of the associated moves. This should cover all possible cases:
                    # - all moves are done and invoiced
                    # - a PO line is split into multiple moves (e.g. if multiple pickings): some
                    #   pickings are done, some are in progress, some are cancelled
                    for po_line in po.order_line:
                        if (po_line.move_ids and
                                all(move.state in ('done', 'cancel') for move in po_line.move_ids) and
                                not all(move.state == 'cancel' for move in po_line.move_ids) and
                                all(move.invoice_state == 'invoiced' for move in po_line.move_ids if move.state == 'done')
                                and po_line.invoice_lines and all(
                                    line.invoice_id.state not in ['draft', 'cancel'] for line in po_line.invoice_lines)):
                            is_invoiced.append(po_line.id)
                        elif po_line.product_id.type == 'service':
                            is_invoiced.append(po_line.id)
                else:
                    for po_line in po.order_line:
                        if (po_line.invoice_lines and
                                all(line.invoice_id.state not in ['draft', 'cancel'] for line in po_line.invoice_lines)):
                            is_invoiced.append(po_line.id)
                if is_invoiced:
                    self.pool['purchase.order.line'].write(cr, uid, is_invoiced, {'invoiced': True})
                    a = a + is_invoiced
        print(len(a))

    # old.api
    def correct_purchase_done(self, cr, uid, context=None):
        ids = self.pool.get('purchase.order').search(cr, uid, [('state', 'not in', ('draft', 'cancel', 'done'))],context)
        _logger.info("IDS: %s",ids)
        i=0
        for po in self.browse(cr, uid, ids, context=context):
            if po.invoiced and po.shipped:
                _logger.info('ok')
                for po_line in po.order_line:
                    _logger.info('line')
                    for line in po_line.invoice_lines:
                        if line.invoice_id.state == 'paid':
                            self.pool['purchase.order'].write(cr, uid, [po.id], {'state': 'done'})
                            _logger.info("PO NAME: %s",po.name)
                            i+=1
                            _logger.info('COMPTEUR: %s',i)
                            break
                    break

    @api.multi
    def closed_partial_button(self):
        self.closed_partial=True

    def force_confirm_order(self, cr, uid, ids, context=None):
        todo = []
        for po in self.browse(cr, uid, ids, context=context):
            if not any(line.state != 'cancel' for line in po.order_line):
                raise osv.except_osv(_('Error!'),
                                     _('You cannot confirm a purchase order without any purchase order line.'))
            if po.invoice_method == 'picking' and not any(
                    [l.product_id and l.product_id.type in ('product', 'consu') and l.state != 'cancel' for l in
                     po.order_line]):
                raise osv.except_osv(
                    _('Error!'),
                    _(
                        "You cannot confirm a purchase order with Invoice Control Method 'Based on incoming shipments' that doesn't contain any stockable item."))
            for line in po.order_line:
                if line.state == 'draft':
                    todo.append(line.id)
        self.pool.get('purchase.order.line').action_confirm(cr, uid, todo, context)
        for id in ids:
            self.write(cr, uid, [id], {'state': 'confirmed', 'validator': uid}, context=context)
        return True


    #old.api
    def action_picking_create(self, cr, uid, ids, context=None):
        picking_id=False
        for order in self.browse(cr, uid, ids):
            if order.invoice_method == 'picking':
                picking_vals = {
                    'picking_type_id': order.picking_type_id.id,
                    'partner_id': order.partner_id.id,
                    'date': order.date_order,
                    'origin': order.name+'|'+order.partner_ref
                }
                picking_id = self.pool.get('stock.picking').create(cr, uid, picking_vals, context=context)
                self._create_stock_moves(cr, uid, order, order.order_line, picking_id, context=context)
        return picking_id

    #old.api    
    def _prepare_order_line_move(self, cr, uid, order, order_line, picking_id, group_id, context=None):
        ''' prepare the stock move data from the PO line. This function returns a list of dictionary ready to be used in stock.move's create()'''
        product_uom = self.pool.get('product.uom')
        price_unit = order_line.price_unit
        if order_line.product_uom.id != order_line.product_id.uom_id.id:
            price_unit *= order_line.product_uom.factor / order_line.product_id.uom_id.factor
        if order.currency_id.id != order.company_id.currency_id.id:
            #we don't round the price_unit, as we may want to store the standard price with more digits than allowed by the currency
            price_unit = self.pool.get('res.currency').compute(cr, uid, order.currency_id.id, order.company_id.currency_id.id, price_unit, round=False, context=context)
        res = []
        if order.location_id.usage == 'customer':
            name = order_line.product_id.with_context(dict(context or {}, lang=order.dest_address_id.lang)).name
        else:
            name = order_line.name or ''
        move_template = {
            'name': name,
            'product_id': order_line.product_id.id,
            'product_uom': order_line.product_uom.id,
            'product_uos': order_line.product_uom.id,
            'date': order.date_order,
            'date_expected': order_line.date_planned,
            'location_id': order.partner_id.property_stock_supplier.id,
            'location_dest_id': order.location_id.id,
            'picking_id': picking_id,
            'partner_id': order.dest_address_id.id,
            'move_dest_id': False,
            'state': 'draft',
            'purchase_line_id': order_line.id,
            'company_id': order.company_id.id,
            'price_unit': price_unit * (1 - (order_line.discount or 0.0) / 100.0) * (1 - (order.add_disc or 0.0) / 100.0),
            'picking_type_id': order.picking_type_id.id,
            'group_id': group_id,
            'procurement_id': False,
            'origin': order.name,
            'route_ids': order.picking_type_id.warehouse_id and [(6, 0, [x.id for x in order.picking_type_id.warehouse_id.route_ids])] or [],
            'warehouse_id':order.picking_type_id.warehouse_id.id,
            'invoice_state': order.invoice_method == 'picking' and '2binvoiced' or 'none',
        }

        diff_quantity = order_line.product_qty
        for procurement in order_line.procurement_ids:
            procurement_qty = product_uom._compute_qty(cr, uid, procurement.product_uom.id, procurement.product_qty, to_uom_id=order_line.product_uom.id)
            tmp = move_template.copy()
            tmp.update({
                'product_uom_qty': min(procurement_qty, diff_quantity),
                'product_uos_qty': min(procurement_qty, diff_quantity),
                'move_dest_id': procurement.move_dest_id.id,  #move destination is same as procurement destination
                'group_id': procurement.group_id.id or group_id,  #move group is same as group of procurements if it exists, otherwise take another group
                'procurement_id': procurement.id,
                'invoice_state': procurement.rule_id.invoice_state or (procurement.location_id and procurement.location_id.usage == 'customer' and procurement.invoice_state=='2binvoiced' and '2binvoiced') or (order.invoice_method == 'picking' and '2binvoiced') or 'none', #dropship case takes from sale
                'propagate': procurement.rule_id.propagate,
            })
            diff_quantity -= min(procurement_qty, diff_quantity)
            res.append(tmp)
        #if the order line has a bigger quantity than the procurement it was for (manually changed or minimal quantity), then
        #split the future stock move in two because the route followed may be different.
        if float_compare(diff_quantity, 0.0, precision_rounding=order_line.product_uom.rounding) > 0:
            move_template['product_uom_qty'] = diff_quantity
            move_template['product_uos_qty'] = diff_quantity
            res.append(move_template)
        return res

        
class purchase_order_line(models.Model):
    _inherit = 'purchase.order.line'
    _name = 'purchase.order.line'

    
    note = fields.Char('Note')
    product_uom = fields.Many2one('product.uom', 'Product Unit of Measure', required=True, default=False)
    product_tmpl_id = fields.Many2one(string='product template id', related='product_id.product_tmpl_id',
                                      relation='product.template', readonly=True, store=False)
    currency_list_price = fields.Float(related='product_tmpl_id.currency_list_price', readonly=True,string='List price', store=False, digits=dp.get_precision('Product Price'))
    product_sale_uom = fields.Many2one(related='product_tmpl_id.uom_id',store=False)
    sale_uom = fields.Char(related='product_sale_uom.name', readonly=True,string='Sale Unit of Measure', store=False)
    product_currency_id = fields.Many2one(related='product_tmpl_id.currency_id',store=False)
    sale_currency_symbol = fields.Char(related='product_currency_id.symbol', readonly=True,string='Sale Currency', store=False)

class stock_picking(models.Model):
    _inherit = "stock.picking"


    declaration_id = fields.Many2one(related='invoice_id.declaration_id', string='declaration',store=False)
    #num_ve_ee = fields.Char(related='invoice_id.num_ve_ee', type='Char', store=False, string ='Numero ve ee')

class stock_move(models.Model):
    _inherit = "stock.move"


    declaration = fields.Many2one(related='picking_id.declaration_id', string='Num SE', store=False)

class purchase_object(models.Model):
    _name = "purchase.object"

    name = fields.Char('Object', required=True)
