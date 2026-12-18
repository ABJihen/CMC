
# -*- coding: utf-8 -*-
from tempfile import TemporaryFile
from openerp import models, fields, api, _
import base64
import csv
from openerp.exceptions import except_orm, Warning, RedirectWarning
import openerp.addons.decimal_precision as dp


class import_delivery(models.TransientModel):
    """ Delivery Import """
    _name = "import.delivery"

    data= fields.Binary('File', required=True)


    @api.multi
    def _detect_delimiter(self,csvFile):
        header = csv.reader(csvFile, delimiter='\t', quotechar=' ')

        for row in header:
            #print'row============row',row
            if ';' in row[0]:
                return ";"
            if ',' in row[0]:
                return ","

        return ","

    @api.multi
    def import_delivery_order(self):

        picking_obj_pool = self.env['stock.picking']
        move_line = self.env['stock.move']
        product_object = self.env['product.product']
        #test=False

        if self.env.context.has_key('active_id'):
            pick_obj = picking_obj_pool.browse(self.env.context['active_id'])

        if pick_obj.state == 'done':
            raise except_orm(_('Error'), _('Delivery Order in Done State.'))

        try:
            #defin delimeter
            fileobj = TemporaryFile('w+')
            fileobj.write(base64.decodestring(self.data))
            fileobj.seek(0)
            delim=self._detect_delimiter(fileobj)

            #import data
            file = TemporaryFile('w+')
            file.write(base64.decodestring(self.data))
            file.seek(0)
            reader = csv.reader(file, delimiter=delim, quotechar=' ')
            for row in reader:
                if row[0]!='Code ArTicle':
                    product_ids=product_object.search([('baracode_cmc','=',int(row[0]))])
                    if(not len(product_ids)):
                        product_ids=product_object.search([('baracode_cmc','=',row[0])])
                    move= move_line.search([('picking_id','=',pick_obj.id),('product_id','in',product_ids.ids)])
                    if len(move):
                        if pick_obj.picking_type_code=='outgoing' and float(row[1]) > move.product_qty:
                            raise except_orm(_('Error'), _('Products Quantity is Less Than File Products Quantity.'))
                        else:
                            move.write({'product_confirmed_qty':(row[1])})
                            #test=True

           # if pick_obj and test:
            #    pick_obj.action_confirm()
        finally:
            fileobj.close()
        return True

class stock_picking(models.Model):
    _inherit = "stock.picking"

    @api.multi
    def action_import(self):

        return {
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'import.delivery',
            'type': 'ir.actions.act_window',
            'target': 'new',

            }


    @api.cr_uid_ids_context
    def action_confirm_qty(self, cr, uid, picking, context=None):
        if not context:
            context = {}

        context.update({
            'active_model': self._name,
            'active_ids': picking,
            'active_id': len(picking) and picking[0] or False
        })

        created_id = self.pool['stock.confirmer_details_cmc'].create(cr, uid, {'picking_id': len(picking) and picking[0] or False}, context)
        return self.pool['stock.confirmer_details_cmc'].wizard_view(cr, uid, created_id, context)

    @api.cr_uid_ids_context
    def action_confirm_loctaion(self, cr, uid, picking, context=None):
        if not context:
            context = {}

        context.update({
            'active_model': self._name,
            'active_ids': picking,
            'active_id': len(picking) and picking[0] or False
        })

        created_id = self.pool['stock.confirmer.location'].create(cr, uid, {'picking_id': len(picking) and picking[0] or False}, context)
        return self.pool['stock.confirmer.location'].wizard_view(cr, uid, created_id, context)
        
    @api.one
    @api.depends('state')
    def _get_amount_total(self):
        pick=self
        total=0.0
        if pick.picking_type_code in('outgoing','incoming'):
            for move in pick.move_lines:
                if move.state!='cancel':
                    tot_line=0.0
                    if pick.state=='done':
                        if move.discount>0:
                            tot_line=(move.price * move.product_uom_qty * (100 - move.discount)) /100
                        else:
                            tot_line=move.price * move.product_uom_qty
                    else:
                        if move.discount>0:
                            tot_line=(move.price * move.product_confirmed_qty * (100 - move.discount)) /100
                        else:
                            tot_line=move.price * move.product_confirmed_qty
                    total=tot_line+total
        self.amount_total=total


class stock_move(models.Model):
    _inherit = "stock.move"

    product_confirmed_qty = fields.Float('Quantity Confirmed', default=0.0, copy=False, digits=dp.get_precision('Product Unit of Measure'),)

    def check_before_action_done(self, cr, uid, operation_or_move,
                                 context=None):
        """
        Method to check operation or move plus lot_id
        easiest inherit cases before action done
        """
        self.check_before_done_no_negative(
            cr, uid, operation_or_move.product_id.id,
            operation_or_move.product_uom_id.id,
            operation_or_move.product_confirmed_qty,
            operation_or_move.location_id.id,
            lot_id=operation_or_move.lot_id.id,
            context=context)
        return True


#----------------------------------------------------------
# Quants
#----------------------------------------------------------

class stock_quant(models.Model):
    """
    Quants are the smallest unit of stock physical instances
    """
    _inherit = "stock.quant"

    product_confirmed_qty = fields.Float(string="Quantity Confirmed", digits=dp.get_precision('Product Unit of Measure'), default=0, required=True)
    product_weight = fields.Float(string="product_weight", digits=dp.get_precision('Product Unit of Measure'), default=0, required=True)

class stock_pack_operation(models.Model):
    _inherit = "stock.pack.operation"

    product_confirmed_qty = fields.Float(string="Quantity Confirmed", digits=dp.get_precision('Product Unit of Measure'), default=0, required=True)
    product_weight = fields.Float(string="product_weight", digits=dp.get_precision('Product Unit of Measure'), default=0, required=True)