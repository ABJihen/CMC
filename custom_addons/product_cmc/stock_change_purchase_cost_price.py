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

from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp

class change_purchase_cost_price(models.TransientModel):
    _name = "stock.change.purchase.cost.price"
    _description = "Change Purchase Cost Price"

    new_purchase_cost_price = fields.Float(string='Price', required=True, digits=dp.get_precision('Product Price'),
                                  help="If cost price is increased, stock variation account will be debited "
                                        "and stock output account will be credited with the value = (difference of amount * quantity available).\n"
                                        "If cost price is decreased, stock variation account will be creadited and stock input account will be debited.")

    @api.v7                                    
    def default_get(self, cr, uid, fields, context=None):
        """ To get default values for the object.
         @param self: The object pointer.
         @param cr: A database cursor
         @param uid: ID of the user currently logged in
         @param fields: List of fields for which we want default values
         @param context: A standard dictionary
         @return: A dictionary which of fields with values.
        """
        if context is None:
            context = {}
        product_pool = self.pool.get('product.product')
        product_obj = product_pool.browse(cr, uid, context.get('active_id', False))
        res = super(change_purchase_cost_price, self).default_get(cr, uid, fields, context=context)


        new_purchase_cost_price = product_obj.purchase_cost_price

        if 'new_purchase_cost_price' in fields:
            res.update({'new_purchase_cost_price': new_purchase_cost_price})


        return res


    @api.v7
    def change_purchase_cost_price(self, cr, uid, ids, context=None):
        """ Changes the Standard Price of Product.
            And creates an account move accordingly.
        @param self: The object pointer.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param ids: List of IDs selected
        @param context: A standard dictionary
        @return:
        """
        if context is None:
            context = {}
        rec_id = context and context.get('active_id', False)
        assert rec_id, _('Active ID is not set in Context.')
        prod_obj = self.pool.get('product.product')
        res = self.browse(cr, uid, ids, context=context)
        datas = {
            'new_purchase_cost_price' : res[0].new_purchase_cost_price,
        }
        prod_obj.do_change_purchase_cost_price(cr, uid, [rec_id], datas, context)
        return {'type': 'ir.actions.act_window_close'}


class product_product(models.Model):
    _inherit = "product.product"
    
    @api.v7
    def do_change_purchase_cost_price(self, cr, uid, ids, datas, context=None):
        """ Changes the purchase_cost_price  of Product .       
        @return:

        """       
        if context is None:
            context = {}
        new_purchase_cost_price = datas.get('new_purchase_cost_price', 0.0)       
        self.write(cr, uid, ids, {'purchase_cost_price': new_purchase_cost_price})


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: