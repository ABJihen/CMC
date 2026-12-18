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
from openerp.osv import expression,osv
import logging
_logger = logging.getLogger(__name__)


class change_purchase_cost_price(models.TransientModel):
    _inherit = "stock.change.purchase.cost.price"
    _description = "Change Purchase Cost Price"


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
        product=prod_obj.browse(cr, uid, [rec_id], context=context)
        res = self.browse(cr, uid, ids, context=context)
        datas = {
            'new_purchase_cost_price' : res[0].new_purchase_cost_price,
        }        
        if res[0].new_purchase_cost_price >= product.purchase_cost_price:
            prod_obj.do_change_purchase_cost_price(cr, uid, [rec_id], datas, context)
            return {'type': 'ir.actions.act_window_close'}
        else:
            flag=self.pool.get('res.users').has_group(cr, uid,'base.group_system') 
            if not flag:
                raise osv.except_osv(_('Error!'),_('You cannot reduce the purchase cost price, \n please send mail to your administrator for this request \n (support.dsi@cmctunisia.com)'))  
            prod_obj.do_change_purchase_cost_price(cr, uid, [rec_id], datas, context)
            return {'type': 'ir.actions.act_window_close'}



# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: