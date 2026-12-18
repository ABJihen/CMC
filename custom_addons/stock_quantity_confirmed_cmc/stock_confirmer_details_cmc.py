from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
from datetime import date, datetime
from openerp.tools.float_utils import float_compare, float_round
from openerp.exceptions import except_orm, Warning, RedirectWarning

class stock_transfer_details(models.TransientModel):
    _inherit = 'stock.transfer_details'
    
    def default_get(self, cr, uid, fields, context=None):
        if context is None: context = {}
        res = super(stock_transfer_details, self).default_get(cr, uid, fields, context=context)
        picking_ids = context.get('active_ids', [])
        active_model = context.get('active_model')

        if not picking_ids or len(picking_ids) != 1:
            # Partial Picking Processing may only be done for one picking at a time
            return res
        assert active_model in ('stock.picking'), 'Bad context propagation'
        picking_id, = picking_ids
        picking = self.pool.get('stock.picking').browse(cr, uid, picking_id, context=context)
        items = []
        packs = []
        if not picking.pack_operation_ids:
            picking.do_prepare_partial()
        for op in picking.pack_operation_ids:
            item = {
                'packop_id': op.id,
                'product_id': op.product_id.id,
                'product_uom_id': op.product_uom_id.id,
                'quantity': op.product_qty,
                'product_confirmed_qty': op.product_confirmed_qty,
                'product_weight': op.product_weight,
                'package_id': op.package_id.id,
                'lot_id': op.lot_id.id,
                'sourceloc_id': op.location_id.id,
                'destinationloc_id': op.location_dest_id.id,
                'result_package_id': op.result_package_id.id,
                'date': op.date, 
                'owner_id': op.owner_id.id,
            }
            if op.product_id:
                items.append(item)
            elif op.package_id:
                packs.append(item)
        res.update(item_ids=items)
        res.update(packop_ids=packs)
        return res

    @api.one
    def do_detailed_transfer(self):
        processed_ids = []
        # Create new and update existing pack operations
        test_qty=0
        test_state = False
        for lstits in [self.item_ids, self.packop_ids]:
            for prod in lstits:
                pack_datas = {
                'product_id': prod.product_id.id,
                'product_uom_id': prod.product_uom_id.id,
                'product_qty': prod.product_confirmed_qty,
                'product_confirmed_qty': prod.product_confirmed_qty,
                'product_weight': prod.product_weight,
                'package_id': prod.package_id.id,
                'lot_id': prod.lot_id.id,
                'location_id': prod.sourceloc_id.id,
                'location_dest_id': prod.destinationloc_id.id,
                'result_package_id': prod.result_package_id.id,
                'date': prod.date if prod.date else datetime.now(),
                'owner_id': prod.owner_id.id,
                }
                move_links= self.env['stock.move.operation.link'].search([('operation_id', '=', prod.packop_id.id)])
                for move_link in move_links:
                    test_qty=test_qty+ move_link.move_id.product_confirmed_qty
                    if move_link.move_id.state == 'done':
                        test_state = True

                if prod.packop_id:
                    prod.packop_id.write(pack_datas)
                    processed_ids.append(prod.packop_id.id)
                else:
                    pack_datas['picking_id'] = self.picking_id.id
                    packop_id = self.env['stock.pack.operation'].create(pack_datas)
                    processed_ids.append(packop_id.id)
        # Delete the others
        packops = self.env['stock.pack.operation'].search(['&', ('picking_id', '=', self.picking_id.id), '!', ('id', 'in', processed_ids)])
        for packop in packops:
            packop.unlink()

        # Execute the transfer of the picking
        if test_qty==0:
            raise except_orm(_('Error!'), _('please confirm qtys.'))
        if test_state == True:
            raise except_orm(_('Error!'), _('This picking is alerady done.'))
        self.picking_id.do_transfer()

        return True

   
    
class stock_transfer_details_items(models.TransientModel):
    _inherit = 'stock.transfer_details_items'


    @api.one
    @api.depends('transfer_id')
    def _get_picking_type_code(self):
        code=self.transfer_id.picking_id.picking_type_code
        self.picking_type_code=code

    product_confirmed_qty = fields.Float(string="Quantity Confirmed", digits=dp.get_precision('Product Unit of Measure'), required=True)
    product_weight = fields.Float(string="Weight", digits=dp.get_precision('Product Unit of Measure'), required=True)
    picking_type_code=fields.Char(compute='_get_picking_type_code', readonly=True, string="picking type code", store=False)


class stock_confirmer_details_cmc(models.TransientModel):
    _name = 'stock.confirmer_details_cmc'
    _description = 'Picking wizard'

    @api.one
    @api.depends('picking_id')
    def _get_picking_type_code(self):
        code=self.picking_id.picking_type_id.code
        self.picking_type_code=code    
    
    picking_id = fields.Many2one('stock.picking', 'Picking')
    item_ids = fields.One2many('stock.confirmer_details_items_cmc', 'transfer_id', 'Items', domain=[('product_id', '!=', False)])
    packop_ids = fields.One2many('stock.confirmer_details_items_cmc', 'transfer_id', 'Packs', domain=[('product_id', '=', False)])
    picking_source_location_id = fields.Many2one('stock.location', string="Head source location", related='picking_id.location_id', store=False, readonly=True)
    picking_destination_location_id = fields.Many2one('stock.location', string="Head destination location", related='picking_id.location_dest_id', store=False, readonly=True)
    picking_type_code=fields.Char(compute='_get_picking_type_code', readonly=True, string="picking type code", store=False)
    
    def default_get(self, cr, uid, fields, context=None):
        if context is None: context = {}
        res = super(stock_confirmer_details_cmc, self).default_get(cr, uid, fields, context=context)
        picking_ids = context.get('active_ids', [])
        active_model = context.get('active_model')

        if not picking_ids or len(picking_ids) != 1:
            # Partial Picking Processing may only be done for one picking at a time
            return res
        assert active_model in ('stock.picking'), 'Bad context propagation'
        picking_id, = picking_ids
        picking = self.pool.get('stock.picking').browse(cr, uid, picking_id, context=context)
        items = []
        packs = []
        if not picking.pack_operation_ids:
            if picking.picking_type_code == 'outgoing':
                self.do_prepare_partial_draft(cr, uid,[ picking_id], context=context)
            else:
                picking.do_prepare_partial()
        for op in picking.pack_operation_ids:

            item = {
                'packop_id': op.id,
                'product_id': op.product_id.id,
                'product_uom_id': op.product_uom_id.id,
                'quantity': op.product_qty,
                'product_confirmed_qty': op.product_confirmed_qty,
                'product_weight': op.product_weight,
                'package_id': op.package_id.id,
                'lot_id': op.lot_id.id,
                'sourceloc_id': op.location_id.id,
                'destinationloc_id': op.location_dest_id.id,
                'result_package_id': op.result_package_id.id,
                'date': op.date, 
                'owner_id': op.owner_id.id,

            }
            if op.product_id:
                items.append(item)
            elif op.package_id:
                packs.append(item)
        res.update(item_ids=items)
        res.update(packop_ids=packs)
        return res

    @api.cr_uid_ids_context
    def do_prepare_partial_draft(self, cr, uid, picking_ids, context=None):
        context = context or {}
        pack_operation_obj = self.pool.get('stock.pack.operation')
        #used to avoid recomputing the remaining quantities at each new pack operation created
        ctx = context.copy()
        ctx['no_recompute'] = True

        #get list of existing operations and delete them
        existing_package_ids = pack_operation_obj.search(cr, uid, [('picking_id', 'in', picking_ids)], context=context)
        if existing_package_ids:
            pack_operation_obj.unlink(cr, uid, existing_package_ids, context)
        for picking in self.pool.get('stock.picking').browse(cr, uid, picking_ids, context=context):
            forced_qties = {}  # Quantity remaining after calculating reserved quants
            picking_quants = []
            #Calculate packages, reserved quants, qtys of this picking's moves
            for move in picking.move_lines.filtered(lambda r: r.state != 'cancel'):
               # if move.state not in ('assigned', 'confirmed'):
               #     continue
                move_quants = move.reserved_quant_ids
                picking_quants += move_quants
                forced_qty = (move.state in ('draft','confirmed')) and move.product_qty - sum([x.qty for x in move_quants]) or 0
                #if we used force_assign() on the move, or if the move is incoming, forced_qty > 0
                if float_compare(forced_qty, 0, precision_rounding=move.product_id.uom_id.rounding) > 0:
                    if forced_qties.get(move.product_id):
                        forced_qties[move.product_id] += forced_qty
                    else:
                        forced_qties[move.product_id] = forced_qty

            for vals in self.pool.get('stock.picking')._prepare_pack_ops(cr, uid, picking, picking_quants, forced_qties, context=context):
                pack_operation_obj.create(cr, uid, vals, context=ctx)
        #recompute the remaining quantities all at once
        self.pool.get('stock.picking').do_recompute_remaining_quantities(cr, uid, picking_ids, context=context)
        self.pool.get('stock.picking').write(cr, uid, picking_ids, {'recompute_pack_op': False}, context=context)

    @api.one
    def do_detailed_transfer(self):
        processed_ids = []
        # Create new and update existing pack operations
        test_qty=0
        for lstits in [self.item_ids, self.packop_ids]:
            for prod in lstits:
                pack_datas = {
                    'product_id': prod.product_id.id,
                    'product_uom_id': prod.product_uom_id.id,
                    'product_qty': prod.quantity,
                    'product_confirmed_qty': prod.product_confirmed_qty,
                    'product_weight': prod.product_weight,
                    'package_id': prod.package_id.id,
                    'lot_id': prod.lot_id.id,
                    'location_id': prod.sourceloc_id.id,
                    'location_dest_id': prod.destinationloc_id.id,
                    'result_package_id': prod.result_package_id.id,
                    'date': prod.date if prod.date else datetime.now(),
                    'owner_id': prod.owner_id.id,
                }
                parameter_obj = self.pool.get('ir.config_parameter')
                key = parameter_obj.get_param(self._cr, self._uid, 'test.confirm.qty')
                total=0
                i=0
                move_links= self.env['stock.move.operation.link'].search([('operation_id', '=', prod.packop_id.id)])
                nobr=len(move_links)
                for move_link in move_links:
                    i=i+1
                    if move_link.move_id.origin_returned_move_id:
                        move_link.move_id.write({'product_confirmed_qty': prod.product_confirmed_qty,
                                                 'product_weight': prod.product_weight})

                    elif move_link.move_id.picking_id.picking_type_code=="outgoing":
                        if(prod.product_confirmed_qty-total>=move_link.move_id.product_qty and prod.product_confirmed_qty>move_link.move_id.product_qty and i<nobr):
                            move_link.move_id.write({'product_confirmed_qty': move_link.move_id.product_qty,'product_weight':prod.product_weight})                     		 
                        elif(prod.product_confirmed_qty-total>=move_link.move_id.product_qty and prod.product_confirmed_qty>move_link.move_id.product_qty and i==nobr):
                            move_link.move_id.write({'product_confirmed_qty': prod.product_confirmed_qty-total,'product_weight':prod.product_weight})                           		 
                        elif(prod.product_confirmed_qty-total>0):
                            move_link.move_id.write({'product_confirmed_qty': prod.product_confirmed_qty-total,'product_weight':prod.product_weight})		 
                        elif(prod.product_confirmed_qty-total<0):
                            move_link.move_id.write({'product_confirmed_qty': 0.0,'product_weight':prod.product_weight})
                        elif(prod.product_confirmed_qty==0):
                            move_link.move_id.write({'product_confirmed_qty': 0.0,'product_weight':prod.product_weight})
                        total=total+move_link.move_id.product_qty
                        
                    else:
                        uom_obj = self.env["product.uom"]
                        quantity_converted= uom_obj._compute_qty_obj(prod.product_uom_id,  prod.product_confirmed_qty, move_link.move_id.product_uom, rounding_method='HALF-UP')
                        if(quantity_converted-total>=move_link.move_id.product_qty and quantity_converted>move_link.move_id.product_qty and i<nobr):
                            move_link.move_id.write({'product_confirmed_qty': move_link.move_id.product_qty,'product_weight':prod.product_weight})
                        elif(quantity_converted-total>=move_link.move_id.product_qty and quantity_converted>move_link.move_id.product_qty and i==nobr):
                            move_link.move_id.write({'product_confirmed_qty': quantity_converted-total,'product_weight':prod.product_weight})
                        elif(quantity_converted-total>0):
                            move_link.move_id.write({'product_confirmed_qty': quantity_converted-total,'product_weight':prod.product_weight})
                        elif(quantity_converted-total<0):
                            move_link.move_id.write({'product_confirmed_qty': 0.0,'product_weight':prod.product_weight})
                        elif(prod.product_confirmed_qty==0):
                            move_link.move_id.write({'product_confirmed_qty': 0.0,'product_weight':prod.product_weight})
                        total=total+move_link.move_id.product_qty
                        #move_link.move_id.write({'product_confirmed_qty':quantity_converted,'product_weight':prod.product_weight})
                    
                    test_qty=test_qty+ prod.product_confirmed_qty
                    
                    if move_link.move_id.picking_id.picking_type_code=="outgoing":
                        if key=='true':
                            if prod.product_confirmed_qty>prod.quantity:
                                raise except_orm(_('Error!'), _('the confirm quantity is over than sale quantity.'))
                    if move_link.move_id.state=='draft':
                        self.pool.get('stock.move').action_confirm(self._cr, self._uid, [move_link.move_id.id], context=self.env.context)
			
	        
                   
                if prod.packop_id:
                    prod.packop_id.write(pack_datas)
                    processed_ids.append(prod.packop_id.id)
                else:
                    pack_datas['picking_id'] = self.picking_id.id
                    packop_id = self.env['stock.pack.operation'].create(pack_datas)
                    processed_ids.append(packop_id.id)

        if test_qty==0:
            raise except_orm(_('Error!'), _('please confirm qtys.'))
        #pack_ops = self.env['stock.pack.operation'].search(['&', ('picking_id', '=', self.picking_id.id), '!', ('id', 'in', processed_ids)])

        return True

    @api.multi
    def wizard_view(self):
        view = self.env.ref('stock_quantity_confirmed_cmc.view_stock_enter_confirmer_details_cmc')

        return {
            'name': _('Enter confirmer details'),
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'stock.confirmer_details_cmc',
            'views': [(view.id, 'form')],
            'view_id': view.id,
            'target': 'new',
            'res_id': self.ids[0],
            'context': self.env.context,
        }

    @api.one 
    def action_auto_check(self):
        """ auto check quantity.
        @return: True
        """
        processed_ids = []
        # Create new and update existing pack operations
        for lstits in [self.item_ids, self.packop_ids]:
            for prod in lstits:
                pack_datas = {
                    'product_id': prod.product_id.id,
                    'product_uom_id': prod.product_uom_id.id,
                    'product_qty': prod.quantity,
                    'product_confirmed_qty': prod.quantity,
                    'product_weight': prod.product_weight,
                    'package_id': prod.package_id.id,
                    'lot_id': prod.lot_id.id,
                    'location_id': prod.sourceloc_id.id,
                    'location_dest_id': prod.destinationloc_id.id,
                    'result_package_id': prod.result_package_id.id,
                    'date': prod.date if prod.date else datetime.now(),
                    'owner_id': prod.owner_id.id,
                }

                move_links= self.env['stock.move.operation.link'].search([('operation_id', '=', prod.packop_id.id)])

                for move_link in move_links:
                    if move_link.move_id.picking_id.picking_type_code=="incoming":
                        move_link.move_id.write({'product_confirmed_qty': move_link.move_id.product_uom_qty,'product_weight':prod.product_weight})
                    if move_link.move_id.state=='draft':
                        self.pool.get('stock.move').action_confirm(self._cr, self._uid, [move_link.move_id.id], context=self.env.context)				        
                   
                if prod.packop_id:
                    prod.packop_id.write(pack_datas)
                    processed_ids.append(prod.packop_id.id)
                else:
                    pack_datas['picking_id'] = self.picking_id.id
                    packop_id = self.env['stock.pack.operation'].create(pack_datas)
                    processed_ids.append(packop_id.id)


        return True
	
class stock_confirmer_details_items_cmc(models.TransientModel):
    _name = 'stock.confirmer_details_items_cmc'
    _description = 'Picking wizard items CMC'

    @api.one
    @api.depends('transfer_id')
    def _get_picking_type_code(self):
        code=self.transfer_id.picking_id.picking_type_code
        self.picking_type_code=code

    transfer_id = fields.Many2one('stock.confirmer_details_cmc', 'Transfer')
    packop_id = fields.Many2one('stock.pack.operation', 'Operation')
    product_id = fields.Many2one('product.product', 'Product')
    product_uom_id = fields.Many2one('product.uom', 'Product Unit of Measure')
    quantity = fields.Float('Quantity', digits=dp.get_precision('Product Unit of Measure'), default = 1.0)
    package_id = fields.Many2one('stock.quant.package', 'Source package', domain="['|', ('location_id', 'child_of', sourceloc_id), ('location_id','=',False)]")
    lot_id = fields.Many2one('stock.production.lot', 'Lot/Serial Number')
    sourceloc_id = fields.Many2one('stock.location', 'Source Location', required=True)
    destinationloc_id = fields.Many2one('stock.location', 'Destination Location', required=True)
    result_package_id = fields.Many2one('stock.quant.package', 'Destination package', domain="['|', ('location_id', 'child_of', destinationloc_id), ('location_id','=',False)]")
    date = fields.Datetime('Date')
    owner_id = fields.Many2one('res.partner', 'Owner', help="Owner of the quants")
    product_confirmed_qty = fields.Float(string="Quantity Confirmed", digits=dp.get_precision('Product Unit of Measure'), required=True)
    product_weight = fields.Float(string="Weight", digits=dp.get_precision('Product Unit of Measure'), required=True)
    picking_type_code=fields.Char(compute='_get_picking_type_code', readonly=True, string="picking type code",store=False)


    @api.multi
    def product_confirmed_qty_change(self, product_confirmed_qty, product_id, packop_id,product_uom_id):
        warning = {}
        operations= self.env['stock.move.operation.link'].search([('operation_id', '=', packop_id)])
        key = self.env['ir.config_parameter'].get_param('test.confirm.qty')
        qty=0
        qty_pur=0
        qty_sale=0
        quantity_converted= product_confirmed_qty
        for op in operations:
            move=op.move_id
            if(move.invoice_line_id):
                if move.invoice_line_id.invoice_id.type == 'in_invoice':
                    if product_id == move.invoice_line_id.product_id.id:
                        qty=qty+move.invoice_line_id.quantity
            if(move.purchase_line_id):
                if product_id == move.purchase_line_id.product_id.id:
                    qty_pur=qty_pur+move.purchase_line_id.product_qty
            elif(move.procurement_id.sale_line_id):
                if product_id == move.procurement_id.sale_line_id.product_id.id:
                    qty_sale = qty_sale + move.procurement_id.sale_line_id.product_uom_qty

            uom_obj = self.env["product.uom"]
            product_uom= self.env["product.uom"].browse(product_uom_id)
            quantity_converted= uom_obj._compute_qty_obj(product_uom,  product_confirmed_qty, move.product_uom, rounding_method='HALF-UP')

        if(qty>0 and qty!=quantity_converted):
            for op in operations:
                move=op.move_id
                if(move.nbr_error<3):
                    nr_error= 1 + move.nbr_error
                    move.write({'nbr_error': nr_error})
                    title = _('Error!')
                    message = _('The quantity is diffirent to invoice quantity')
                    warning = {
                            'title': title,
                            'message': message
                        }

        if(qty_pur>0 and qty_pur!=quantity_converted):
            for op in operations:
                move=op.move_id
                if(move.nbr_error<3):
                    nr_error= 1 + move.nbr_error
                    move.write({'nbr_error': nr_error})
                    title = _('Error!')
                    message = _('The quantity is diffirent to purchase quantity')
                    warning = {
                            'title': title,
                            'message': message
                            }

        if (qty_sale > 0 and qty_sale < quantity_converted and key == 'False'):
            for op in operations:
                move = op.move_id
                if (move.nbr_error < 3):
                    nr_error = 1 + move.nbr_error
                    move.write({'nbr_error': nr_error})
                    title = _('Error!')
                    message = _('The quantity is diffirent to sale quantity')
                    warning = {
                        'title': title,
                        'message': message
                    }
        return {'value': {'product_confirmed_qty': product_confirmed_qty},'warning':warning}

class stock_confirmer_location(models.TransientModel):
    _name = 'stock.confirmer.location'
    _description = 'Location wizard'

    @api.model
    def _get_source_location(self):
	source_location=False
        for move_id in self.picking_id.move_lines:
	    if not source_location:
		source_location=move_id.location_id
            elif source_location.id != move_id.location_id.id:
		raise except_orm(_('Error!'), _('You have many location in move'))  
	return source_location


    @api.model
    def _get_destination_location(self):
	destination_location=False
        for move_id in self.picking_id.move_lines:
	    if not destination_location:
		destination_location=move_id.location_dest_id
            elif destination_location.id != move_id.location_dest_id.id:
		raise except_orm(_('Error!'), _('You have many destination location in move'))  
	
	return destination_location
   
    
    picking_id = fields.Many2one('stock.picking', 'Picking')
    source_location = fields.Many2one('stock.location', string='Source location',  required=True)
    destination_location = fields.Many2one('stock.location', string='Destination location',  required=True)    

    
    def default_get(self, cr, uid, fields, context=None):
        if context is None: context = {}
	res = super(stock_confirmer_location, self).default_get(cr, uid, fields, context=context)
	picking_ids = context.get('active_ids', [])
	active_model = context.get('active_model')

        if not picking_ids or len(picking_ids) != 1:
            # Partial Picking Processing may only be done for one picking at a time
            return res
        assert active_model in ('stock.picking'), 'Bad context propagation'
        picking_id, = picking_ids
        picking = self.pool.get('stock.picking').browse(cr, uid, picking_id, context=context)
        src_location=False
	dest_location=False
        for move_id in picking.move_lines:
	    if not src_location:
		src_location=move_id.location_id.id
            elif src_location != move_id.location_id.id:
		raise except_orm(_('Error!'), _('You have many location in move')) 
	    if not dest_location:
		dest_location=move_id.location_dest_id.id
            elif dest_location != move_id.location_dest_id.id:
		raise except_orm(_('Error!'), _('You have many destination location in move'))  
        res.update(source_location=src_location)
        res.update(destination_location=dest_location)
        return res
        
        
    @api.multi 
    def action_change_location(self):
        """ auto change location.
        @return: True
        """
        for move_id in self.picking_id.move_lines:      
            move_id.write({'location_id':self.source_location.id,'location_dest_id':self.destination_location.id})
        return True
        
    @api.multi
    def wizard_view(self):
        view = self.env.ref('stock_quantity_confirmed_cmc.view_stock_enter_confirmer_location')

        return {
            'name': _('Enter confirmer location'),
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'stock.confirmer.location',
            'views': [(view.id, 'form')],
            'view_id': view.id,
            'target': 'new',
            'res_id': self.ids[0],
            'context': self.env.context,
        }









